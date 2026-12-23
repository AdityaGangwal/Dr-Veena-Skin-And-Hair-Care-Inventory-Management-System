"""Bound concurrent password hashing operations."""

from collections.abc import Iterator
from contextlib import contextmanager
from functools import lru_cache
from threading import BoundedSemaphore


class PasswordCapacityError(Exception):
    """Raised when password operation capacity is exhausted."""


@lru_cache(maxsize=1)
def get_password_semaphore(
    max_concurrent: int,
) -> BoundedSemaphore:
    """Return the process-local password operation limiter."""

    return BoundedSemaphore(max_concurrent)


@contextmanager
def password_operation_slot(
    semaphore: BoundedSemaphore,
) -> Iterator[None]:
    """Acquire and safely release password operation capacity."""

    acquired = semaphore.acquire(blocking=False)

    if not acquired:
        raise PasswordCapacityError(
            "Password operation capacity exhausted."
        )

    try:
        yield

    finally:
        semaphore.release()
