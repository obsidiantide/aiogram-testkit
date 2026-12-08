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
