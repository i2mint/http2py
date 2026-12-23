"""Every 2xx answer is a success; one without a body gives None."""

import json

import pytest
import requests

from http2py.decorators import (
    handle_binary_resp,
    handle_json_resp,
    handle_raw_resp,
)

HANDLERS = [handle_json_resp, handle_raw_resp, handle_binary_resp]


def _response(status_code, content=b""):
    resp = requests.Response()
    resp.status_code, resp._content = status_code, content
    return resp


def _wrapped(output):
    return ("wrapped", output)


@pytest.mark.parametrize("status_code", [200, 201, 202, 203, 206])
def test_every_success_is_decoded(status_code):
    resp = _response(status_code, b'{"a": 1}')
    assert handle_json_resp(_wrapped)(resp) == _wrapped({"a": 1})
    assert handle_raw_resp(_wrapped)(resp) == _wrapped('{"a": 1}')
    assert handle_binary_resp(_wrapped, loads=bytes)(resp) == _wrapped(b'{"a": 1}')


@pytest.mark.parametrize("handler", HANDLERS)
@pytest.mark.parametrize("status_code", [204, 205])
def test_no_content_gives_none(handler, status_code):
    assert handler(_wrapped)(_response(status_code)) is None


@pytest.mark.parametrize("status_code", [200, 201, 202])
def test_an_empty_body_where_json_is_expected_gives_none(status_code):
    assert handle_json_resp(_wrapped)(_response(status_code)) is None


def test_an_empty_binary_body_is_none_unless_there_is_a_decoder():
    assert handle_binary_resp(_wrapped)(_response(201)) is None
    assert handle_binary_resp(_wrapped, loads=bytes)(_response(201)) == _wrapped(b"")


def test_a_body_that_is_not_json_still_raises():
    with pytest.raises(json.JSONDecodeError):
        handle_json_resp(_wrapped)(_response(200, b"<html>"))


@pytest.mark.parametrize("status_code", [199, 300, 304, 500])
def test_other_statuses_still_raise(status_code):
    with pytest.raises(RuntimeError):
        handle_raw_resp(_wrapped)(_response(status_code, b"x"))
