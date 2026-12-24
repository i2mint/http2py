"""The bearer login: what is posted, and where a refresh goes."""

import json

import pytest
from i2.errors import AuthorizationError
from requests import ConnectionError, Response, Session

from http2py import HttpClient

LOGIN, REFRESH = "http://example.org/login", "http://example.org/refresh"
DETAILS = {
    "login_url": LOGIN,
    "refresh_url": REFRESH,
    "login_inputs": ["email", "password"],
    "refresh_inputs": ["refresh_token"],
    "outputs": ["jwt", "refresh_token"],
}
INPUTS = {"email": "e", "password": "p"}


def _response(answer, status_code=200):
    response = Response()
    response.status_code = status_code
    is_text = isinstance(answer, str)
    response._content = (answer if is_text else json.dumps(answer)).encode()
    return response


@pytest.fixture
def service(monkeypatch):
    """The answers by url, and the posts received."""
    answers = {
        LOGIN: _response({"jwt": "login-1", "refresh_token": "r1"}),
        REFRESH: _response({"jwt": "refresh-1", "refresh_token": "r2"}),
    }
    posts = []

    def request(method, url, json=None, **kwargs):
        posts.append((url, dict(json)))
        if isinstance(answers[url], Exception):
            raise answers[url]
        return answers[url]

    monkeypatch.setattr("http2py.client.request", request)
    return answers, posts


def _client(*, details=DETAILS, cls=HttpClient, **auth_kwargs):
    schemes = {"bearerAuth": {"x-login": details}}
    spec = {
        "info": {"title": "t", "version": "1"},
        "servers": [{"url": "http://example.org"}],
        "security": {"bearerAuth": []},
        "components": {"securitySchemes": schemes},
        "paths": {},
    }
    return cls(spec, **auth_kwargs)


def _authorization(client):
    return client.session.headers.get("Authorization")


def test_a_refresh_posts_the_refresh_inputs_to_the_refresh_url(service):
    _, posts = service
    client = _client(**INPUTS)
    client.ensure_login()
    client.refresh_login()
    assert posts == [(LOGIN, INPUTS), (REFRESH, {"refresh_token": "r1"})]
    assert _authorization(client) == "Bearer refresh-1"
    assert client.refresh_inputs == {"refresh_token": "r2"}


def test_a_refresh_token_that_is_not_renewed_stays(service):
    answers, _ = service
    client = _client(**INPUTS)
    client.ensure_login()
    answers[REFRESH] = _response({"jwt": "refresh-1"})
    client.refresh_login()
    assert client.refresh_inputs == {"refresh_token": "r1"}


REFUSALS = [
    _response({"error": "expired"}),
    _response({"detail": "expired"}, 401),
    _response("<html>", 502),
    _response("<html>"),
    _response({}),
    _response(None),
    _response(["x"]),
    ConnectionError("no answer"),
]


@pytest.mark.parametrize("refusal", REFUSALS)
def test_a_refused_refresh_is_a_login(service, refusal):
    answers, posts = service
    client = _client(**INPUTS)
    client.ensure_login()
    answers[REFRESH] = refusal
    client.refresh_login()
    assert [url for url, _ in posts] == [LOGIN, REFRESH, LOGIN]
    assert _authorization(client) == "Bearer login-1"


@pytest.mark.parametrize("refusal", REFUSALS)
def test_a_refused_refresh_without_login_inputs_raises(service, refusal):
    answers, posts = service
    client = _client(jwt="given")
    client.refresh_inputs["refresh_token"] = "r1"
    answers[REFRESH] = refusal
    with pytest.raises((AuthorizationError, ValueError, ConnectionError)):
        client.refresh_login()
    assert [url for url, _ in posts] == [REFRESH]
    assert _authorization(client) == "Bearer given"


def test_without_a_refresh_url_a_refresh_is_a_login(service):
    _, posts = service
    details = {k: v for k, v in DETAILS.items() if k != "refresh_url"}
    client = _client(details=details, **INPUTS)
    client.ensure_login()
    client.refresh_login()
    assert [url for url, _ in posts] == [LOGIN, LOGIN]


@pytest.mark.parametrize("empty", ["", None])
def test_empty_login_inputs_are_not_posted(service, empty):
    _, posts = service
    with pytest.raises(ValueError, match="without any login inputs"):
        _client(email=empty, password=empty).ensure_login()
    assert posts == []
    _client(email="e", password=empty).ensure_login()
    assert posts == [(LOGIN, {"email": "e"})]


def test_a_profile_replaces_the_login_inputs(service, tmp_path):
    _, posts = service
    config = tmp_path / "credentials.json"
    config.write_text(json.dumps({"other": {"email": "", "password": "q"}}))
    client = _client(**INPUTS)
    client.set_profile("other", str(config))
    assert posts == [(LOGIN, {"password": "q"})]


def test_inputs_that_are_false_or_zero_are_posted(service):
    _, posts = service
    details = {**DETAILS, "login_inputs": ["account", "remember"]}
    _client(details=details, account=0, remember=False).ensure_login()
    assert posts == [(LOGIN, {"account": 0, "remember": False})]


def test_a_refresh_takes_the_login_inputs_that_it_asks_for(service):
    _, posts = service
    details = {**DETAILS, "refresh_inputs": ["email", "refresh_token"]}
    client = _client(details=details, **INPUTS)
    client.ensure_login()
    client.refresh_login()
    assert posts[-1] == (REFRESH, {"email": "e", "refresh_token": "r1"})


@pytest.mark.parametrize("answer", [{"jwt": "other-1"}, {"error": "refused"}])
def test_a_profile_starts_without_refresh_inputs(service, tmp_path, answer):
    answers, posts = service
    config = tmp_path / "credentials.json"
    config.write_text(json.dumps({"other": {"email": "o", "password": "q"}}))
    client = _client(**INPUTS)
    client.ensure_login()
    answers[LOGIN] = _response(answer)
    for login in (lambda: client.set_profile("other", str(config)), client.refresh_login):
        try:
            login()
        except AuthorizationError:
            assert "error" in answer
            assert _authorization(client) is None
        assert posts[-1] == (LOGIN, {"email": "o", "password": "q"})


def test_the_refresh_url_of_a_subclass_is_used(service):
    _, posts = service

    class Client(HttpClient):
        refresh_url = REFRESH

    details = {**DETAILS, "refresh_url": "http://example.org/of-the-document"}
    client = _client(cls=Client, details=details, **INPUTS)
    client.ensure_login()
    client.refresh_login()
    assert posts[-1][0] == REFRESH


def test_a_refresh_without_declared_security(service):
    _, posts = service

    class Client(HttpClient):
        refresh_url = REFRESH

    spec = {"info": {"title": "t", "version": "1"}, "servers": [{"url": "http://example.org"}], "paths": {}}
    state = {"session": Session(), "refresh_inputs": {"refresh_token": "r1"}}
    Client(spec, session_state=state).refresh_login()
    assert posts == [(REFRESH, {"refresh_token": "r1"})]
