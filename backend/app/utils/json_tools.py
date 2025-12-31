from __future__ import annotations

import orjson
from pydantic import BaseModel, ValidationError


class LLMOutputError(ValueError):
    pass


def parse_and_validate_json(raw: str, model: type[BaseModel]) -> BaseModel:
    """Parse raw JSON and validate with Pydantic.

    We keep this strict: if the LLM produces non-JSON or invalid JSON, we fail fast.
    The UI never sees raw LLM text.
    """
    try:
        data = orjson.loads(raw)
    except Exception as e:
        raise LLMOutputError("LLM did not return valid JSON.") from e

    try:
        return model.model_validate(data)
    except ValidationError as e:
        raise LLMOutputError("LLM JSON did not match expected schema.") from e
