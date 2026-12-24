"""The main entry point: a python object facading an http service.

:class:`HttpClient` takes an OpenAPI specification (a dict, or the URL of one)
and exposes each declared route as a normal python method.
"""

import warnings

from glom import glom
from requests import RequestException, request, get, Session
from i2.errors import AuthorizationError

from http2py.authentication import mk_auth, DFLT_CONFIG_FILENAME
from http2py.py2request import (
    DFLT_BINARY_DUMPS,
    _route_name,
    mk_method_spec_from_openapi_method_spec,
    mk_request_function,
)
from http2py.decorators import check_loads


class HttpClient:
    """
    A client class meant as an interface to an HTTP service with one or more routes
    defined with an OpenAPI spec.

    Every route is in ``client.routes`` (a ``{name: method}`` dict), and is also an
    attribute of the client (``client.<name>``) as long as its name neither starts
    with ``_`` nor is already an attribute the client works with: a spec, possibly
    served by a remote, must not be able to replace the client's own attributes (such
    as ``session`` or ``handle_request``). A route that cannot be an attribute is
    still reachable as ``client.routes[name]``, and a warning says so. The purely
    informational attributes (``title``, ``version``, ``base_url``), which the client
    never reads after ``__init__``, can be taken by a route.
    """

    auth_type = ""
    login_input_keys = []
    login_url = ""
    openapi_spec = {}
    refresh_url = ""
    refresh_input_keys = []
    session = None
    login_args = None  # set by init_security; declared so no route can take the name
    login_response_keys = ()  # idem
    # Set by __init__ but never read afterwards, so a route may take these names.
    _route_shadowable_attrs = frozenset({"title", "version", "base_url"})

    def __init__(
        self,
        openapi_spec=None,
        url=None,
        session_state=None,
        base_url=None,
        verify_cert=True,
        *,
        binary_loads=None,
        binary_dumps=DFLT_BINARY_DUMPS,
        **auth_kwargs,
    ) -> None:
        """
        Initialize the client with an OpenAPI spec and optional authentication inputs

        :param openapi_spec: A server specification in OpenAPI format
        :param url: The url to fetch the OpenAPI specification. It will overwrite `openapi_spec` if provided.
        :param session_state: ``{"session": ..., "refresh_inputs": {...}}`` to share
            one session, with the credentials on it (a login included), between clients
            of the same service. By default each client has its own. An ``api_key`` or
            ``jwt`` given here is put on the session used, shared or not, so on a shared
            session the last client given one replaces the earlier one's.
        :param base_url: A base url to enforce if you don't want to take the base url from the OpenAPI spec
        :param verify_cert: If True, it verifies the SSL certificate validity for each https request.
        :param binary_loads: How to decode binary (octet-stream) responses. By
            default they are NOT unpickled (that would let the server run code on
            this client) and raise ``BinaryResponseNotDecoded``; pass ``bytes``,
            a decoder of your own, or ``http2py.decorators.unsafe_pickle_loads``
            if the server is fully trusted.
        :param binary_dumps: How to encode binary request bodies (default
            ``pickle.dumps``).

        :Keyword Arguments:
            * *api_key*
              The API key, if using API key auth
            * account, email, password, etc. *
              Input values to be passed to the login url, if using bearer auth

        """
        self.verify_cert = verify_cert
        check_loads(binary_loads)
        self.binary_loads = binary_loads
        self.binary_dumps = binary_dumps
        if url and not openapi_spec:
            openapi_spec = get(url, verify=self.verify_cert).json()
        self.openapi_spec = openapi_spec
        server_info = openapi_spec["info"]
        self.title = server_info["title"]
        self.version = server_info["version"]
        if base_url:
            self.base_url = base_url
        else:
            self.base_url = glom(openapi_spec, "servers.0.url")
        if not session_state:
            # Each client has its own session: its credentials go to its own service.
            session_state = {"session": Session(), "refresh_inputs": {}}
        self.session = session_state.get("session")
        if not self.session:
            raise ValueError("No session provided when instantiating HttpClient")
        self.refresh_inputs = session_state.get("refresh_inputs")
        if self.refresh_inputs is None:
            raise ValueError("No refresh inputs provided when instantiating HttpClient")
        if openapi_spec.get("security", None):
            self.init_security(openapi_spec, **auth_kwargs)
        self.routes = {}
        # Names derived from the spec must avoid every explicit name, and a suffixed
        # name must not take the natural name of a route that comes later.
        self._explicit_route_names, self._natural_route_names = set(), set()
        for pathname, path_spec in openapi_spec["paths"].items():
            for http_method, spec in path_spec.items():
                if not isinstance(spec, dict):
                    continue
                if spec.get("x-method_name"):
                    self._explicit_route_names.add(spec["x-method_name"])
                else:
                    self._natural_route_names.add(
                        _route_name(
                            spec, http_method, pathname, self.base_url + pathname
                        )
                    )
        for pathname, path_spec in openapi_spec["paths"].items():
            url_template = self.base_url + pathname
            for http_method, openapi_method_spec in path_spec.items():
                self.register_method(
                    url_template, http_method, openapi_method_spec, pathname=pathname
                )

    def init_security(self, openapi_spec, **auth_kwargs) -> None:
        security = openapi_spec["security"]
        auth_type = list(security.keys())[0]
        if auth_type == "apiKey":
            self.auth_type = "api_key"
            api_key = auth_kwargs.get("api_key", None)
            if api_key:
                self.set_header({"Authorization": api_key})
        elif auth_type == "bearerAuth":
            self.auth_type = "login"
            login_details = glom(
                openapi_spec,
                "components.securitySchemes.bearerAuth.x-login",
                default={},
            )
            self.login_url = login_details.get("login_url", None)
            self.login_input_keys = login_details.get("login_inputs", [])
            # that of a subclass, if it has one, is before the document's
            self.refresh_url = type(self).refresh_url or login_details.get(
                "refresh_url", ""
            )
            self.login_args = self._filled_login_inputs(auth_kwargs)
            self.refresh_input_keys = login_details.get("refresh_inputs", [])
            self.login_response_keys = login_details.get("outputs", [])
            jwt = auth_kwargs.get("jwt", None)
            if jwt:
                self.set_header({"Authorization": f"Bearer {jwt}"})

    def _filled_login_inputs(self, inputs) -> dict:
        return {
            k: v
            for k, v in inputs.items()
            if k in self.login_input_keys and v not in (None, "")
        }

    def register_method(
        self, url_template, http_method, openapi_method_spec, *, pathname=None
    ) -> None:
        content_type = None
        if "requestBody" in openapi_method_spec:
            content_type = next(
                iter(glom(openapi_method_spec, "requestBody.content").keys())
            )
        method_spec = mk_method_spec_from_openapi_method_spec(
            openapi_method_spec,
            method=http_method,
            url_template=url_template,
            content_type=content_type,
            pathname=pathname,
        )
        if not openapi_method_spec.get("x-method_name"):
            method_spec["method_name"] = self._unique_derived_name(
                method_spec["method_name"], url_template
            )
        func = mk_request_function(
            method_spec,
            dispatch=self.handle_request,
            verify_cert=self.verify_cert,
            binary_loads=self.binary_loads,
            binary_dumps=self.binary_dumps,
        )
        func.method_spec = method_spec
        func.content_type = content_type
        funcname = func.__name__
        method = func.__get__(self)
        if "routes" not in vars(self):  # e.g. a subclass that skips HttpClient.__init__
            self.routes = {}
        if funcname in self.routes:
            warnings.warn(
                f"Two routes are named {funcname!r} ({url_template!r} replaces the "
                "earlier one): give each its own x-method_name.",
                stacklevel=3,
            )
        can_be_attribute = self._can_be_route_attribute(funcname)
        self.routes[funcname] = method
        if can_be_attribute:
            setattr(self, funcname, method)
        else:
            warnings.warn(
                f"Route {funcname!r} is not set as an attribute of the client: the name "
                f"starts with '_' or is already an attribute of {type(self).__name__}. "
                f"Call it as client.routes[{funcname!r}](...).",
                stacklevel=3,
            )

    def _unique_derived_name(self, name, url_template):
        """``name``, a name derived from the spec (operationId, or method and path),
        made unique among the routes so far and the explicit ``x-method_name`` ones: the
        first route keeps it, later ones get ``_2``, ``_3``, ... in spec order (so
        a route added before another with the same name renames the other; give
        routes an ``x-method_name`` to pin their names). Explicit names are never
        changed. A client that skips ``__init__`` knows no explicit names yet."""
        taken = set(getattr(self, "routes", ())) | getattr(
            self, "_explicit_route_names", set()
        )
        if name not in taken:
            return name
        taken |= getattr(self, "_natural_route_names", set())
        n = 2
        while f"{name}_{n}" in taken:
            n += 1
        unique = f"{name}_{n}"
        warnings.warn(
            f"Another route is already named {name!r}: {url_template!r} is named "
            f"{unique!r} (give each route its own x-method_name to choose).",
            stacklevel=4,
        )
        return unique

    def _can_be_route_attribute(self, name) -> bool:
        """Whether a route called ``name`` may be set as an attribute of the client:
        the name is public, and is not an attribute the client works with already
        (an earlier route of the same name, or a ``_route_shadowable_attrs`` one, can
        be replaced)."""
        if name.startswith("_"):
            return False
        if name in self.routes and vars(self).get(name) is self.routes[name]:
            return True
        if name in self._route_shadowable_attrs:
            return True
        return not (hasattr(type(self), name) or name in vars(self))

    def handle_request(self, method, url, **_request_kwargs):
        self.ensure_login()
        return self.session.request(method, url, **_request_kwargs)

    def set_header(self, header) -> None:
        self.session.headers.update(header)

    def ensure_login(self):
        if self.auth_type != "login":
            return True
        if not self.session.headers.get("Authorization", None):
            return self._login()
        return True

    def _login(self):
        if not self.login_url:
            raise ValueError(
                "Login was called without a login url. "
                "Check your initialization arguments for HttpClient."
            )
        if not self.login_args:
            raise ValueError(
                "Login was called without any login inputs. "
                "Check your initialization arguments for HttpClient, or pass the "
                "session_state of a client that is logged in to share its session."
            )
        login_result = request("post", self.login_url, json=self.login_args).json()
        return self.receive_login(login_result)

    def refresh_login(self):
        """Renew the credentials at the refresh url, or by a login: without a refresh
        url or refresh inputs, or if the refresh fails and there are login inputs.

        The refresh inputs that a login does not give, such as an account name, are
        taken from the login inputs."""
        if not self.refresh_url or not self.refresh_inputs:
            return self._login()
        inputs = {
            k: v
            for k, v in (self.login_args or {}).items()
            if k in self.refresh_input_keys
        }
        try:
            response = request(
                "post", self.refresh_url, json={**inputs, **self.refresh_inputs}
            )
            if not response.ok:
                raise AuthorizationError(
                    f"The refresh was refused (status {response.status_code})"
                )
            refresh_result = response.json()
            if not isinstance(refresh_result, dict):
                raise AuthorizationError("The refresh gave no object")
            if "jwt" in self.login_response_keys and not refresh_result.get("jwt"):
                raise AuthorizationError(
                    refresh_result.get("error") or "The refresh gave no jwt"
                )
            return self.receive_login(refresh_result)
        # RequestException: no answer; ValueError: an answer that is not JSON
        except (AuthorizationError, RequestException, ValueError):
            if not self.login_args:
                raise
            return self._login()

    def receive_login(self, login_result) -> None:
        error = login_result.get("error", None)
        if error:
            raise AuthorizationError(error)
        for key in self.login_response_keys:
            value = login_result.get(key, None)
            if key == "jwt":
                auth_header = {"Authorization": f"Bearer {value}"}
                self.set_header(auth_header)
            elif key in self.refresh_input_keys and value is not None:
                self.refresh_inputs[key] = value  # else the one in use stays

    def set_profile(self, profile: str, config: str = DFLT_CONFIG_FILENAME) -> None:
        new_auth = mk_auth({}, self.login_input_keys, config, profile)
        if not new_auth:
            raise KeyError(
                f"Could not find authentication credentials for profile {profile} in file {config}"
            )
        self.login_args = self._filled_login_inputs(new_auth)
        # a profile starts afresh
        self.refresh_inputs.clear()
        self.session.headers.pop("Authorization", None)
        self._login()

    def is_request_method(self, methodname):
        method = getattr(self, methodname)
        return method and hasattr(method, "method_spec")
