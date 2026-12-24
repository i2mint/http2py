"""A client can be built whatever success statuses its routes declare."""

import pytest
from requests import Response

from http2py import HttpClient

JSON = {"content": {"application/json": {}}}
TEXT = {"content": {"text/plain": {}}}


class _Session:
    """A session whose every answer is the one given."""

    headers = {}

    def __init__(self, status_code, content):
        self.response = Response()
        self.response.status_code, self.response._content = status_code, content

    def request(self, method, url, **kwargs):
        return self.response


def _client(responses, *, answer=(200, b"")):
    spec = {
        "info": {"title": "t", "version": "1"},
        "servers": [{"url": "http://example.org"}],
        "paths": {"/a": {"post": {"x-method_name": "a", "responses": responses}}},
    }
    if responses is None:
        del spec["paths"]["/a"]["post"]["responses"]
    state = {"session": _Session(*answer), "refresh_inputs": {}}
    return HttpClient(spec, session_state=state)


@pytest.mark.parametrize(
    "responses, answer, expected",
    [
        ({"201": JSON}, (201, b'{"id": 1}'), {"id": 1}),
        ({"204": {"description": "deleted"}}, (204, b""), None),
        ({"404": JSON, "204": {}, "201": JSON}, (201, b"[1]"), [1]),
        ({"200": {}, "201": JSON}, (201, b"[1]"), [1]),
        ({"200": None, "201": JSON}, (201, b"[1]"), [1]),
        ({"200": {"content": {}}}, (200, b"[1]"), "[1]"),
        ({"2XX": JSON}, (202, b"[1]"), [1]),
        ({201: JSON}, (201, b"[1]"), [1]),
        ({"404": JSON}, (200, b"[1]"), "[1]"),
        ({}, (200, b"[1]"), "[1]"),
        (None, (200, b"[1]"), "[1]"),
        # the type of the 200, wherever it stands
        ({"201": TEXT, "200": JSON}, (200, b"[1]"), [1]),
    ],
)
def test_the_answer_is_read_as_the_declared_success(responses, answer, expected):
    assert _client(responses, answer=answer).a() == expected


def test_a_route_without_declared_content_has_no_response_type():
    assert "response_type" not in _client({"204": {}}).a.method_spec
