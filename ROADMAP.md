# Roadmap

## A. Core Features
- [x] Raise exceptions / build responses dynamically via `add_result`
- [x] Per-call result queues (different result for the first and second call)
- [x] `create_inline_query` factory
- [x] `create_chat_member_updated` factory
- [x] `feed_update` helper to feed an update and return recorded requests

## B. Test Coverage
- [x] MockedSession and factory unit tests
- [x] Tests for factories with `bot` binding for every event type
- [x] Python 3.9 / 3.12 CI matrix

## C. Architecture & Refactoring
- [x] Split request inspection helpers into a mixin
- [x] Typed `py.typed` marker and mypy configuration

## D. Performance & Polish
- [x] Usage guide with FSM and middleware examples in README
- [x] pytest plugin exposing `mocked_bot` and `mocked_session` fixtures
- [x] Filter recorded requests by field values in inspection helpers
- [x] Field filters for `count_requests`
- [x] `assert_requested` helper with readable failure messages
- [x] `create_poll_answer` and `create_pre_checkout_query` factories
- [x] `create_shipping_query` and `create_chosen_inline_result` factories
- [x] `assert_request_order` helper to assert the order of recorded requests
- [x] Document inspection helpers (`assert_requested`, `assert_request_order`) in README
- [x] `create_chat_join_request` factory and `chat_join_request` support in `create_update`
- [x] `assert_not_requested` helper for negative assertions
- [x] `clear_requests` on `MockedSession` to keep mocked results between phases
- [x] `get_last_request` helper with field filters
