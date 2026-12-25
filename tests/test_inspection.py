import pytest
from aiogram.methods import GetMe, SendMessage

from aiogram_testkit.inspection import RequestInspectionMixin


class Recorder(RequestInspectionMixin):
    def __init__(self) -> None:
        self.requests = []


def test_empty_recorder():
    r = Recorder()
    assert r.last_request is None
    assert r.get_request(SendMessage) is None
    assert r.find_requests(SendMessage) == []
    assert r.has_request(SendMessage) is False
    assert r.count_requests() == 0


def test_inspection_helpers_work_on_plain_list():
    r = Recorder()
    first = SendMessage(chat_id=1, text="a")
    second = GetMe()
    third = SendMessage(chat_id=2, text="b")
    r.requests.extend([first, second, third])

    assert r.get_request(SendMessage) is first
    assert r.find_requests(SendMessage) == [first, third]
    assert r.has_request(GetMe)
    assert r.count_requests() == 3
    assert r.count_requests(SendMessage) == 2
    assert r.last_request is third


def test_field_filters_narrow_matches():
    r = Recorder()
    a = SendMessage(chat_id=1, text="a")
    b = SendMessage(chat_id=2, text="b")
    c = SendMessage(chat_id=2, text="c")
    r.requests.extend([a, b, c])

    assert r.get_request(SendMessage, chat_id=2) is b
    assert r.find_requests(SendMessage, chat_id=2) == [b, c]
    assert r.find_requests(SendMessage, chat_id=2, text="c") == [c]
    assert r.has_request(SendMessage, text="a")
    assert not r.has_request(SendMessage, text="missing")


def test_field_filter_on_unknown_attribute_never_matches():
    r = Recorder()
    r.requests.append(GetMe())

    assert r.get_request(GetMe, chat_id=1) is None
    assert r.has_request(GetMe, nonexistent=None) is False


def test_count_requests_with_field_filters():
    r = Recorder()
    r.requests.extend([
        SendMessage(chat_id=1, text="a"),
        GetMe(),
        SendMessage(chat_id=1, text="b"),
        SendMessage(chat_id=2, text="c"),
    ])
    assert r.count_requests(SendMessage) == 3
    assert r.count_requests(SendMessage, chat_id=1) == 2
    assert r.count_requests(SendMessage, chat_id=1, text="b") == 1
    assert r.count_requests(SendMessage, chat_id=99) == 0
    assert r.count_requests(GetMe, chat_id=1) == 0


def test_count_requests_fields_require_method_type():
    r = Recorder()
    with pytest.raises(ValueError):
        r.count_requests(chat_id=1)


def test_assert_requested_returns_matches():
    r = Recorder()
    r.requests.extend([SendMessage(chat_id=1, text="a"), GetMe(), SendMessage(chat_id=2, text="b")])
    assert [m.text for m in r.assert_requested(SendMessage)] == ["a", "b"]
    assert len(r.assert_requested(SendMessage, times=1, chat_id=2)) == 1
    assert r.assert_requested(GetMe, times=1) == [r.requests[1]]


def test_assert_requested_failure_message_lists_recorded_requests():
    r = Recorder()
    r.requests.extend([GetMe()])
    with pytest.raises(AssertionError) as exc:
        r.assert_requested(SendMessage, chat_id=1)
    msg = str(exc.value)
    assert "SendMessage" in msg and "chat_id" in msg and "GetMe" in msg


def test_assert_requested_times_mismatch():
    r = Recorder()
    r.requests.extend([SendMessage(chat_id=1, text="a"), SendMessage(chat_id=1, text="b")])
    with pytest.raises(AssertionError, match="Expected 1 SendMessage"):
        r.assert_requested(SendMessage, times=1)
    with pytest.raises(AssertionError, match="Expected 0"):
        r.assert_requested(SendMessage, times=0)


def test_assert_request_order_accepts_interleaved_subsequence():
    r = Recorder()
    r.requests.extend([GetMe(), SendMessage(chat_id=1, text="a"), GetMe(), SendMessage(chat_id=2, text="b")])
    r.assert_request_order(GetMe, SendMessage)
    r.assert_request_order(SendMessage, SendMessage)
    r.assert_request_order()


def test_assert_request_order_rejects_wrong_order():
    r = Recorder()
    r.requests.extend([SendMessage(chat_id=1, text="a"), GetMe()])
    with pytest.raises(AssertionError, match="GetMe, SendMessage"):
        r.assert_request_order(GetMe, SendMessage)


def test_assert_request_order_does_not_reuse_one_request_twice():
    r = Recorder()
    r.requests.append(GetMe())
    with pytest.raises(AssertionError):
        r.assert_request_order(GetMe, GetMe)


def test_assert_request_order_strict_requires_exact_sequence():
    r = Recorder()
    r.requests.extend([GetMe(), SendMessage(chat_id=1, text="a")])
    r.assert_request_order(GetMe, SendMessage, strict=True)
    with pytest.raises(AssertionError, match="exactly"):
        r.assert_request_order(GetMe, strict=True)
    with pytest.raises(AssertionError):
        r.assert_request_order(SendMessage, GetMe, strict=True)


def test_assert_not_requested_passes_when_absent():
    r = Recorder()
    r.requests.append(SendMessage(chat_id=1, text="a"))
    r.assert_not_requested(GetMe)
    r.assert_not_requested(SendMessage, chat_id=2)


def test_assert_not_requested_fails_with_readable_message():
    r = Recorder()
    r.requests.extend([GetMe(), SendMessage(chat_id=1, text="a")])
    with pytest.raises(AssertionError) as exc:
        r.assert_not_requested(SendMessage, chat_id=1)
    message = str(exc.value)
    assert "Expected no SendMessage requests" in message
    assert "chat_id" in message
    assert "found 1" in message
    assert "GetMe, SendMessage" in message


def test_assert_not_requested_on_empty_recorder():
    Recorder().assert_not_requested(SendMessage)


def test_get_last_request_returns_most_recent_match():
    r = Recorder()
    first = SendMessage(chat_id=1, text="a")
    second = SendMessage(chat_id=2, text="b")
    third = SendMessage(chat_id=1, text="c")
    r.requests.extend([first, second, GetMe(), third])

    assert r.get_last_request(SendMessage) is third
    assert r.get_last_request(SendMessage, chat_id=2) is second
    assert r.get_last_request(SendMessage, chat_id=3) is None
    assert r.get_last_request(GetMe) is r.requests[2]
