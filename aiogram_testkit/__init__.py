"""
aiogram-testkit main module.
"""

from .factories import (
    create_callback_query,
    create_chat,
    create_chat_join_request,
    create_chat_member_updated,
    create_chosen_inline_result,
    create_inline_query,
    create_message,
    create_poll_answer,
    create_pre_checkout_query,
    create_shipping_query,
    create_update,
    create_user,
)
from .dispatcher import feed_update
from .session import MockedSession

__all__ = [
    "MockedSession",
    "create_callback_query",
    "create_chat",
    "create_chat_join_request",
    "create_chat_member_updated",
    "create_chosen_inline_result",
    "create_inline_query",
    "create_message",
    "create_poll_answer",
    "create_pre_checkout_query",
    "create_shipping_query",
    "create_update",
    "create_user",
    "feed_update",
]
