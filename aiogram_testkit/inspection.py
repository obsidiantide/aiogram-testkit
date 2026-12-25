"""Read-only helpers for inspecting requests recorded by a mocked session."""
from typing import Any, Dict, List, Optional, Type, TypeVar

from aiogram.methods import TelegramMethod

T = TypeVar("T", bound=TelegramMethod[Any])


def _matches(req: TelegramMethod[Any], method_type: type, fields: Dict[str, Any]) -> bool:
    if not isinstance(req, method_type):
        return False
    return all(getattr(req, name, _MISSING) == value for name, value in fields.items())


_MISSING = object()


class RequestInspectionMixin:
    """
    Query helpers over a ``requests`` list of recorded Telegram methods.

    Classes using the mixin must provide a ``requests`` attribute.
    """

    requests: List[TelegramMethod[Any]]

    def get_request(self, method_type: Type[T], **fields: Any) -> Optional[T]:
        """
        Returns the first recorded request matching the specified TelegramMethod type.

        Keyword arguments narrow the match to requests whose attributes are
        equal to the given values, e.g. ``get_request(SendMessage, chat_id=1)``.
        """
        for req in self.requests:
            if _matches(req, method_type, fields):
                return req  # type: ignore[return-value]
        return None

    def get_last_request(self, method_type: Type[T], **fields: Any) -> Optional[T]:
        """
        Returns the most recent recorded request matching the specified
        TelegramMethod type and attribute values (see :meth:`get_request`).
        """
        for req in reversed(self.requests):
            if _matches(req, method_type, fields):
                return req  # type: ignore[return-value]
        return None

    def find_requests(self, method_type: Type[T], **fields: Any) -> List[T]:
        """
        Returns all recorded requests matching the specified TelegramMethod type
        and, optionally, attribute values (see :meth:`get_request`).
        """
        return [req for req in self.requests if _matches(req, method_type, fields)]  # type: ignore[misc]

    def has_request(self, method_type: Type[TelegramMethod[Any]], **fields: Any) -> bool:
        """
        Checks whether any request of the specified TelegramMethod type (and
        attribute values, see :meth:`get_request`) was made.
        """
        return any(_matches(req, method_type, fields) for req in self.requests)

    def count_requests(
        self, method_type: Optional[Type[TelegramMethod[Any]]] = None, **fields: Any
    ) -> int:
        """
        Returns the number of recorded requests, optionally filtered by method
        type and attribute values (see :meth:`get_request`).

        Attribute filters require a ``method_type``.
        """
        if method_type is None:
            if fields:
                raise ValueError("field filters require a method_type")
            return len(self.requests)
        return sum(1 for req in self.requests if _matches(req, method_type, fields))

    def assert_requested(
        self, method_type: Type[T], times: Optional[int] = None, **fields: Any
    ) -> List[T]:
        """
        Asserts that matching requests were recorded and returns them.

        With ``times`` the number of matches must equal it exactly; otherwise at
        least one match is required. On failure the message lists the recorded
        request types to make debugging easier.
        """
        matched = self.find_requests(method_type, **fields)
        ok = bool(matched) if times is None else len(matched) == times
        if not ok:
            expected = "at least one" if times is None else str(times)
            recorded = ", ".join(type(r).__name__ for r in self.requests) or "none"
            criteria = f" with {fields}" if fields else ""
            raise AssertionError(
                f"Expected {expected} {method_type.__name__} request(s){criteria}, "
                f"found {len(matched)}. Recorded requests: {recorded}"
            )
        return matched

    def assert_not_requested(self, method_type: Type[TelegramMethod[Any]], **fields: Any) -> None:
        """
        Asserts that no request of the given type (and attribute values, see
        :meth:`get_request`) was recorded.
        """
        matched = self.find_requests(method_type, **fields)
        if matched:
            recorded = ", ".join(type(r).__name__ for r in self.requests)
            criteria = f" with {fields}" if fields else ""
            raise AssertionError(
                f"Expected no {method_type.__name__} requests{criteria}, "
                f"found {len(matched)}. Recorded requests: {recorded}"
            )

    def assert_request_order(
        self, *method_types: Type[TelegramMethod[Any]], strict: bool = False
    ) -> None:
        """
        Asserts that requests of the given types were recorded in this order.

        By default the types must appear as a subsequence of the recorded
        requests (other requests may be interleaved). With ``strict=True`` the
        recorded request types must match the given types exactly.
        """
        recorded = [type(r) for r in self.requests]
        if strict:
            ok = len(recorded) == len(method_types) and all(
                isinstance(r, t) for r, t in zip(self.requests, method_types)
            )
        else:
            it = iter(self.requests)
            ok = all(any(isinstance(r, t) for r in it) for t in method_types)
        if not ok:
            expected = ", ".join(t.__name__ for t in method_types) or "none"
            actual = ", ".join(t.__name__ for t in recorded) or "none"
            mode = "exactly" if strict else "in order"
            raise AssertionError(
                f"Expected requests {mode}: {expected}. Recorded requests: {actual}"
            )

    @property
    def last_request(self) -> Optional[TelegramMethod[Any]]:
        """
        Returns the last recorded request or None if no requests have been made.
        """
        return self.requests[-1] if self.requests else None
