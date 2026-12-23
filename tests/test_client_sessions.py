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


def test_a_keyless_client_does_not_hold_back_a_later_key():
    """As the CLI does: a client made without a key, then one per call with the key."""
    HttpClient(_spec("A", "https://a.example.org"))
    keyed = HttpClient(_spec("A", "https://a.example.org"), api_key="SECRET")
    assert keyed.session.headers["Authorization"] == "SECRET"


def _bearer_spec(title, url):
    spec = _spec(title, url, security=False)
    spec["security"] = {"bearerAuth": []}
    spec["components"] = {
        "securitySchemes": {
            "bearerAuth": {
                "x-login": {
                    "login_url": url + "/login",
                    "login_inputs": ["email", "password"],
                    "refresh_inputs": ["refresh_token"],
                    "outputs": ["jwt", "refresh_token"],
                }
            }
        }
    }
    return spec


class _Response:
    def __init__(self, payload):
        self.payload = payload

    def json(self):
        return self.payload


def test_each_client_logs_in_to_its_own_service(monkeypatch):
    logins = []

    def fake_request(method, url, json=None, **kwargs):
        logins.append(url)
        host = url.split("//")[1].split(".")[0]
        return _Response({"jwt": f"tok-{host}", "refresh_token": f"refresh-{host}"})

    monkeypatch.setattr("http2py.client.request", fake_request)
    a = HttpClient(_bearer_spec("A", "https://a.example.org"), email="e", password="p")
    b = HttpClient(_bearer_spec("B", "https://b.example.org"), email="f", password="q")
    a.ensure_login()
    b.ensure_login()
    assert logins == ["https://a.example.org/login", "https://b.example.org/login"]
    assert a.session.headers["Authorization"] == "Bearer tok-a"
    assert b.session.headers["Authorization"] == "Bearer tok-b"
    assert a.refresh_inputs == {"refresh_token": "refresh-a"}
    assert b.refresh_inputs == {"refresh_token": "refresh-b"}


def test_credentials_go_on_a_passed_session():
    with_key = {"session": Session(), "refresh_inputs": {}}
    HttpClient(_spec("A", "https://a.example.org"), session_state=with_key, api_key="k")
    assert with_key["session"].headers["Authorization"] == "k"
    with_jwt = {"session": Session(), "refresh_inputs": {}}
    HttpClient(
        _bearer_spec("A", "https://a.example.org"), session_state=with_jwt, jwt="J"
    )
    assert with_jwt["session"].headers["Authorization"] == "Bearer J"


def test_an_empty_api_key_sends_no_header():
    """The CLI passes ``api_key=""`` when its config has no key."""
    client = HttpClient(_spec("A", "https://a.example.org"), api_key="")
    assert "Authorization" not in client.session.headers
