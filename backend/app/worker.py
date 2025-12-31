"""Optional Redis-backed worker (RQ).

HiDonor uses in-process `BackgroundTasks` by default to keep local setup simple.
If you need a separate worker process (recommended for production),
you can wire `rq` jobs into this worker.

This file intentionally does not register jobs by default to avoid
partial/inconsistent background execution paths.
"""

from __future__ import annotations

from redis import Redis
from rq import Worker, Queue, Connection

from app.core.config import settings


def main() -> None:
    redis = Redis.from_url(settings.REDIS_URL)
    with Connection(redis):
        worker = Worker([Queue("hidonor")])
        worker.work(with_scheduler=False)


if __name__ == "__main__":
    main()
