"""Async retry with exponential backoff for distributed memory I/O."""

from __future__ import annotations

import asyncio
import logging
from typing import Awaitable, Callable, Optional, TypeVar

logger = logging.getLogger("orion.semmem.resilience")

T = TypeVar("T")


async def retry_async(
    factory: Callable[[], Awaitable[T]],
    *,
    max_retries: int,
    backoff_ms: int,
    label: str = "operation",
) -> T:
    """
    Retry a zero-arg async factory. Caps total backoff to avoid blocking the event loop.
    """
    max_retries = max(1, min(8, max_retries))
    backoff_ms = max(10, backoff_ms)
    last_exc: Optional[BaseException] = None
    for attempt in range(max_retries):
        try:
            return await factory()
        except Exception as exc:
            last_exc = exc
            if attempt >= max_retries - 1:
                logger.warning("%s failed after %s attempts: %s", label, max_retries, exc)
                raise
            delay = min(5.0, (backoff_ms / 1000.0) * (2**attempt))
            await asyncio.sleep(delay)
    assert last_exc is not None
    raise last_exc
