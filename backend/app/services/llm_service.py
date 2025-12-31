from __future__ import annotations

import httpx
import structlog
from tenacity import retry, wait_exponential, stop_after_attempt

from pydantic import BaseModel

from app.core.config import settings
from app.services import prompts
from app.utils.json_tools import parse_and_validate_json, LLMOutputError
from app.utils.prompt_safety import safe_user_content

log = structlog.get_logger()


class LLMService:
    """OpenRouter-backed LLM client with strict output validation."""

    def __init__(self) -> None:
        self.base_url = settings.OPENROUTER_BASE_URL.rstrip("/")
        self.api_key = settings.OPENROUTER_API_KEY

    def _headers(self) -> dict[str, str]:
        if not self.api_key:
            raise RuntimeError("OPENROUTER_API_KEY is not set.")
        return {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
            "HTTP-Referer": "http://localhost",
            "X-Title": "HiDonor",
        }

    def _mock_payload_for(self, model: type[BaseModel]) -> dict:
        """Generate a minimal payload that passes schema validation.

        This is used for tests/dev (`MOCK_LLM=true`) so we can exercise the pipeline
        without calling external services.
        """
        payload: dict = {}
        for name, field in model.model_fields.items():
            if field.default is not None or field.default_factory is not None:
                # Pydantic will supply defaults; we can omit.
                continue
            ann = field.annotation
            # Best-effort placeholders
            if ann in (str,):
                payload[name] = ""
            elif ann in (bool,):
                payload[name] = False
            elif str(ann).startswith("list"):
                payload[name] = []
            elif str(ann).startswith("dict"):
                payload[name] = {}
            else:
                payload[name] = None
        return payload

    @retry(wait=wait_exponential(min=1, max=8), stop=stop_after_attempt(3))
    async def _chat(self, model: str, system: str, user: str) -> str:
        url = f"{self.base_url}/chat/completions"
        payload = {
            "model": model,
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
            "temperature": 0.2,
        }

        async with httpx.AsyncClient(timeout=30.0) as client:
            resp = await client.post(url, headers=self._headers(), json=payload)
            resp.raise_for_status()
            data = resp.json()
            return data["choices"][0]["message"]["content"]

    async def call_json(self, *, model: str, prompt: dict, schema_model: type[BaseModel], **kwargs) -> BaseModel:
        """Call the LLM and validate strict JSON output."""
        if settings.MOCK_LLM:
            return schema_model.model_validate(self._mock_payload_for(schema_model))

        safe_kwargs = dict(kwargs)
        for key in ("document", "snippets", "guidance"):
            if key in safe_kwargs and safe_kwargs[key]:
                safe_kwargs[key] = safe_user_content(str(safe_kwargs[key]))

        user = prompt["user_template"].format(**safe_kwargs)

        raw = await self._chat(model=model, system=prompts.SYSTEM_JSON, user=user)

        try:
            return parse_and_validate_json(raw, schema_model)
        except LLMOutputError:
            log.warning("llm_json_validation_failed", prompt_id=prompt["id"], prompt_version=prompt["version"])
            raise

    async def call_text(self, *, model: str, prompt: dict, **kwargs) -> str:
        """Call the LLM for controlled free-text output."""
        if settings.MOCK_LLM:
            return "Dear Donor,\n\nThis is a mocked proposal letter for testing.\n\nSincerely,\nHiDonor"

        safe_kwargs = dict(kwargs)
        if "guidance" in safe_kwargs and safe_kwargs["guidance"]:
            safe_kwargs["guidance"] = safe_user_content(str(safe_kwargs["guidance"]))
        user = prompt["user_template"].format(**safe_kwargs)
        return await self._chat(model=model, system="You are a careful assistant.", user=user)
