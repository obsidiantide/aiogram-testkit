"""Read-only helpers for inspecting requests recorded by a mocked session."""
from typing import Any, List, Optional, Type, TypeVar

from aiogram.methods import TelegramMethod

T = TypeVar("T", bound=TelegramMethod[Any])


class RequestInspectionMixin:
    """
    Query helpers over a ``requests`` list of recorded Telegram methods.

    Classes using the mixin must provide a ``requests`` attribute.
    """

    requests: List[TelegramMethod[Any]]

    def get_request(self, method_type: Type[T]) -> Optional[T]:
        """
        Returns the first recorded request matching the specified TelegramMethod type.
        """
        for req in self.requests:
            if isinstance(req, method_type):
                return req
        return None

    def find_requests(self, method_type: Type[T]) -> List[T]:
        """
        Returns all recorded requests matching the specified TelegramMethod type.
        """
        return [req for req in self.requests if isinstance(req, method_type)]

    def has_request(self, method_type: Type[TelegramMethod[Any]]) -> bool:
        """
        Checks whether any request of the specified TelegramMethod type was made.
        """
        return any(isinstance(req, method_type) for req in self.requests)

    def count_requests(self, method_type: Optional[Type[TelegramMethod[Any]]] = None) -> int:
        """
        Returns the number of recorded requests, optionally filtered by method type.
        """
        if method_type is None:
            return len(self.requests)
        return sum(1 for req in self.requests if isinstance(req, method_type))

    @property
    def last_request(self) -> Optional[TelegramMethod[Any]]:
        """
        Returns the last recorded request or None if no requests have been made.
        """
        return self.requests[-1] if self.requests else None
