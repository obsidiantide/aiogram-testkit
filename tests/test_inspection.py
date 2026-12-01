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
