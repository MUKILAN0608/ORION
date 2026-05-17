"""Exponential backoff retry for Kafka publish/consume operations."""

from __future__ import annotations

import asyncio
import logging
from typing import Awaitable, Callable, Optional, TypeVar

logger = logging.getLogger("orion.kafka.retry")

T = TypeVar("T")


class RetryPipeline:
    def __init__(self, max_retries: int = 3, base_delay: float = 0.25, max_delay: float = 8.0):
        self.max_retries = max(1, max_retries)
        self.base_delay = base_delay
        self.max_delay = max_delay

    async def run(
        self,
        fn: Callable[[], Awaitable[T]],
        *,
        on_final_failure: Optional[Callable[[Exception], None]] = None,
    ) -> T:
        last_exc: Optional[Exception] = None
        for attempt in range(self.max_retries):
            try:
                return await fn()
            except Exception as exc:
                last_exc = exc
                if attempt >= self.max_retries - 1:
                    break
                delay = min(self.max_delay, self.base_delay * (2**attempt))
                logger.warning("retry %s/%s after %.2fs: %s", attempt + 1, self.max_retries, delay, exc)
                await asyncio.sleep(delay)
        assert last_exc is not None
        if on_final_failure:
            on_final_failure(last_exc)
        raise last_exc
