from datetime import datetime, timezone
from typing import Any, List, Optional

from aiogram.client.bot import Bot
from aiogram.types import (
    CallbackQuery,
    Chat,
    ChatJoinRequest,
    ChatMemberUpdated,
    ChosenInlineResult,
    InlineQuery,
    Message,
    PollAnswer,
    PreCheckoutQuery,
    ShippingAddress,
    ShippingQuery,
    Update,
    User,
)


def create_user(
    id: int = 123456,
    is_bot: bool = False,
    first_name: str = "TestUser",
    last_name: Optional[str] = None,
    username: Optional[str] = "testuser",
    language_code: Optional[str] = "en",
    **kwargs: Any,
) -> User:
    """
    Creates a mock User with sensible defaults.
    """
    return User(
        id=id,
        is_bot=is_bot,
        first_name=first_name,
        last_name=last_name,
        username=username,
        language_code=language_code,
        **kwargs,
    )


def create_chat(
    id: int = 123456,
    type: str = "private",
    title: Optional[str] = None,
    username: Optional[str] = None,
    first_name: Optional[str] = "TestChat",
    **kwargs: Any,
) -> Chat:
    """
    Creates a mock Chat with sensible defaults.
    """
    return Chat(
        id=id,
        type=type,
        title=title,
        username=username,
        first_name=first_name,
        **kwargs,
    )


def create_message(
    text: str = "",
    chat: Optional[Chat] = None,
    from_user: Optional[User] = None,
    message_id: int = 1,
    date: Optional[datetime] = None,
    bot: Optional[Bot] = None,
    chat_id: Optional[int] = None,
    user_id: Optional[int] = None,
    **kwargs: Any,
) -> Message:
    """
    Creates a mock Message with sensible defaults.
    If bot is provided, binds the message to the bot.
    """
    if chat is None:
        effective_chat_id = chat_id if chat_id is not None else 123456
        chat = create_chat(id=effective_chat_id)
    if from_user is None:
        effective_user_id = user_id if user_id is not None else 123456
        from_user = create_user(id=effective_user_id)
    if date is None:
        date = datetime.now(timezone.utc)

    msg = Message(
        message_id=message_id,
        date=date,
        chat=chat,
        from_user=from_user,
        text=text,
        **kwargs,
    )
    if bot is not None:
        msg = msg.as_(bot)
    return msg


def create_callback_query(
    data: Optional[str] = None,
    message: Optional[Message] = None,
    from_user: Optional[User] = None,
    id: str = "cb_query_1",
    chat_instance: str = "test_instance",
    bot: Optional[Bot] = None,
    chat_id: Optional[int] = None,
    user_id: Optional[int] = None,
    **kwargs: Any,
) -> CallbackQuery:
    """
    Creates a mock CallbackQuery with sensible defaults.
    If bot is provided, binds both the query and its inner message to the bot.
    """
    if from_user is None:
        effective_user_id = user_id if user_id is not None else 123456
        from_user = create_user(id=effective_user_id)
    if message is None:
        message = create_message(bot=bot, chat_id=chat_id)
    elif bot is not None:
        message = message.as_(bot)

    cb = CallbackQuery(
        id=id,
        from_user=from_user,
        chat_instance=chat_instance,
        message=message,
        data=data,
        **kwargs,
    )
    if bot is not None:
        cb = cb.as_(bot)
    return cb


def create_inline_query(
    query: str = "",
    from_user: Optional[User] = None,
    id: str = "inline_query_1",
    offset: str = "",
    bot: Optional[Bot] = None,
    user_id: Optional[int] = None,
    **kwargs: Any,
) -> InlineQuery:
    """
    Creates a mock InlineQuery with sensible defaults.
    If bot is provided, binds the query to the bot.
    """
    if from_user is None:
        effective_user_id = user_id if user_id is not None else 123456
        from_user = create_user(id=effective_user_id)

    iq = InlineQuery(
        id=id,
        from_user=from_user,
        query=query,
        offset=offset,
        **kwargs,
    )
    if bot is not None:
        iq = iq.as_(bot)
    return iq


def _chat_member(user: User, status: str) -> dict:
    data: dict = {"status": status, "user": user}
    if status == "kicked":
        # ChatMemberBanned requires until_date; epoch 0 means "forever".
        data["until_date"] = datetime.fromtimestamp(0, tz=timezone.utc)
    return data


def create_chat_member_updated(
    old_status: str = "left",
    new_status: str = "member",
    chat: Optional[Chat] = None,
    from_user: Optional[User] = None,
    member: Optional[User] = None,
    date: Optional[datetime] = None,
    bot: Optional[Bot] = None,
    chat_id: Optional[int] = None,
    user_id: Optional[int] = None,
    **kwargs: Any,
) -> ChatMemberUpdated:
    """
    Creates a mock ChatMemberUpdated describing a status change of `member`
    from `old_status` to `new_status` (e.g. "left" -> "member").
    Statuses "member", "left" and "kicked" are built automatically; for richer
    statuses (administrator, restricted) pass ready `old_chat_member` /
    `new_chat_member` objects via kwargs.
    If bot is provided, binds the object to the bot.
    """
    if chat is None:
        chat = create_chat(id=chat_id if chat_id is not None else 123456)
    if from_user is None:
        from_user = create_user(id=user_id if user_id is not None else 123456)
    if member is None:
        member = from_user
    if date is None:
        date = datetime.now(timezone.utc)

    cmu = ChatMemberUpdated(
        chat=chat,
        from_user=from_user,
        date=date,
        **{
            "old_chat_member": _chat_member(member, old_status),
            "new_chat_member": _chat_member(member, new_status),
            **kwargs,
        },
    )
    if bot is not None:
        cmu = cmu.as_(bot)
    return cmu


def create_poll_answer(
    option_ids: Optional[List[int]] = None,
    poll_id: str = "poll_1",
    user: Optional[User] = None,
    bot: Optional[Bot] = None,
    user_id: Optional[int] = None,
    **kwargs: Any,
) -> PollAnswer:
    """
    Creates a mock PollAnswer. `option_ids` defaults to ``[0]``; pass an
    empty list to simulate a retracted vote.
    If bot is provided, binds the object to the bot.
    """
    if user is None:
        user = create_user(id=user_id if user_id is not None else 123456)

    ids = [0] if option_ids is None else option_ids
    if "option_persistent_ids" in PollAnswer.model_fields:
        # Required by newer aiogram releases; absent in older ones.
        kwargs.setdefault("option_persistent_ids", [str(i) for i in ids])

    pa = PollAnswer(poll_id=poll_id, user=user, option_ids=ids, **kwargs)
    if bot is not None:
        pa = pa.as_(bot)
    return pa


def create_pre_checkout_query(
    total_amount: int = 100,
    currency: str = "USD",
    invoice_payload: str = "payload",
    from_user: Optional[User] = None,
    id: str = "pre_checkout_query_1",
    bot: Optional[Bot] = None,
    user_id: Optional[int] = None,
    **kwargs: Any,
) -> PreCheckoutQuery:
    """
    Creates a mock PreCheckoutQuery. `total_amount` is in the smallest units
    of the currency (e.g. cents).
    If bot is provided, binds the query to the bot.
    """
    if from_user is None:
        from_user = create_user(id=user_id if user_id is not None else 123456)

    pcq = PreCheckoutQuery(
        id=id,
        from_user=from_user,
        currency=currency,
        total_amount=total_amount,
        invoice_payload=invoice_payload,
        **kwargs,
    )
    if bot is not None:
        pcq = pcq.as_(bot)
    return pcq


def create_shipping_query(
    invoice_payload: str = "payload",
    from_user: Optional[User] = None,
    id: str = "shipping_query_1",
    shipping_address: Optional[ShippingAddress] = None,
    bot: Optional[Bot] = None,
    user_id: Optional[int] = None,
    **kwargs: Any,
) -> ShippingQuery:
    """
    Creates a mock ShippingQuery. A default address in the US is used unless
    `shipping_address` is given.
    If bot is provided, binds the query to the bot.
    """
    if from_user is None:
        from_user = create_user(id=user_id if user_id is not None else 123456)
    if shipping_address is None:
        shipping_address = ShippingAddress(
            country_code="US",
            state="CA",
            city="San Francisco",
            street_line1="1 Market St",
            street_line2="",
            post_code="94105",
        )

    sq = ShippingQuery(
        id=id,
        from_user=from_user,
        invoice_payload=invoice_payload,
        shipping_address=shipping_address,
        **kwargs,
    )
    if bot is not None:
        sq = sq.as_(bot)
    return sq


def create_chosen_inline_result(
    result_id: str = "result_1",
    query: str = "query",
    from_user: Optional[User] = None,
    bot: Optional[Bot] = None,
    user_id: Optional[int] = None,
    **kwargs: Any,
) -> ChosenInlineResult:
    """
    Creates a mock ChosenInlineResult.
    If bot is provided, binds the object to the bot.
    """
    if from_user is None:
        from_user = create_user(id=user_id if user_id is not None else 123456)

    cir = ChosenInlineResult(
        result_id=result_id, from_user=from_user, query=query, **kwargs
    )
    if bot is not None:
        cir = cir.as_(bot)
    return cir


def create_chat_join_request(
    chat: Optional[Chat] = None,
    from_user: Optional[User] = None,
    user_chat_id: Optional[int] = None,
    date: Optional[datetime] = None,
    bot: Optional[Bot] = None,
    chat_id: Optional[int] = None,
    user_id: Optional[int] = None,
    **kwargs: Any,
) -> ChatJoinRequest:
    """
    Creates a mock ChatJoinRequest from `from_user` to join `chat`.
    `user_chat_id` defaults to the requesting user's id (private chat id).
    If bot is provided, binds the object to the bot.
    """
    if chat is None:
        chat = create_chat(id=chat_id if chat_id is not None else -100123456, type="supergroup")
    if from_user is None:
        from_user = create_user(id=user_id if user_id is not None else 123456)
    if user_chat_id is None:
        user_chat_id = from_user.id
    if date is None:
        date = datetime.now(timezone.utc)

    cjr = ChatJoinRequest(
        chat=chat,
        from_user=from_user,
        user_chat_id=user_chat_id,
        date=date,
        **kwargs,
    )
    if bot is not None:
        cjr = cjr.as_(bot)
    return cjr


def create_update(
    update_id: int = 10001,
    message: Optional[Message] = None,
    callback_query: Optional[CallbackQuery] = None,
    inline_query: Optional[InlineQuery] = None,
    chat_member: Optional[ChatMemberUpdated] = None,
    my_chat_member: Optional[ChatMemberUpdated] = None,
    poll_answer: Optional[PollAnswer] = None,
    pre_checkout_query: Optional[PreCheckoutQuery] = None,
    shipping_query: Optional[ShippingQuery] = None,
    chosen_inline_result: Optional[ChosenInlineResult] = None,
    chat_join_request: Optional[ChatJoinRequest] = None,
    bot: Optional[Bot] = None,
    **kwargs: Any,
) -> Update:
    """
    Creates a mock Update with sensible defaults.
    If bot is provided, binds the update to the bot.
    """
    upd = Update(
        update_id=update_id,
        message=message,
        callback_query=callback_query,
        inline_query=inline_query,
        chat_member=chat_member,
        my_chat_member=my_chat_member,
        poll_answer=poll_answer,
        pre_checkout_query=pre_checkout_query,
        shipping_query=shipping_query,
        chosen_inline_result=chosen_inline_result,
        chat_join_request=chat_join_request,
        **kwargs,
    )
    if bot is not None:
        upd = upd.as_(bot)
    return upd
