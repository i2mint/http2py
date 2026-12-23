"""Each client has its own session and refresh inputs unless a ``session_state`` is passed."""

from requests import Session

from http2py import HttpClient


def _spec(title, url, *, security=True):
    spec = {
        "openapi": "3.0.2",
        "info": {"title": title, "version": "0.1"},
        "servers": [{"url": url}],
        "paths": {
            "/ping": {
                "get": {
                    "responses": {
                        "200": {
                            "description": "ok",
                            "content": {"application/json": {"schema": {}}},
                        }
                    }
                }
            }
        },
    }
    if security:
        spec["security"] = {"apiKey": []}
    return spec


def test_two_clients_keep_their_own_api_keys():
    a = HttpClient(_spec("A", "https://a.example.org"), api_key="key-a")
    b = HttpClient(_spec("B", "https://b.example.org"), api_key="key-b")
    assert a.session is not b.session
    assert a.session.headers["Authorization"] == "key-a"
    assert b.session.headers["Authorization"] == "key-b"


def test_clients_do_not_share_refresh_inputs():
    a = HttpClient(_spec("A", "https://a.example.org", security=False))
    b = HttpClient(_spec("B", "https://b.example.org", security=False))
    a.refresh_inputs["refresh_token"] = "for-a"
    assert b.refresh_inputs == {}


def test_a_passed_session_state_is_shared():
    state = {"session": Session(), "refresh_inputs": {}}
    a = HttpClient(
        _spec("A", "https://a.example.org", security=False), session_state=state
    )
    b = HttpClient(
        _spec("A", "https://a.example.org", security=False), session_state=state
    )
    assert a.session is b.session is state["session"]
    assert a.refresh_inputs is b.refresh_inputs is state["refresh_inputs"]
