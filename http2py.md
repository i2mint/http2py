> built 2026-12-24 08:43 UTC from a10a683 (master) · http2py 0.1.48. Details: build_info.json

# index.html.md

**Note: A new, lighterweight, more modern replacement: [ho](https://github.com/i2mint/ho)**

# http2py: (Http) requests for humans

[Documentation here](https://i2mint.github.io/http2py/)

Tools to make python functions that call http web services, so the function takes the python arguments you care about and returns the python object you want, with http kept under the hood.

```bash
pip install http2py
```

Say what the request looks like and what you want back from the response, and get a function:

```python
from http2py import mk_request_function

get_stars = mk_request_function(
    {
        "method": "get",
        "url_template": "https://api.example.com/repos/{owner}/{name}",
        "output_trans": lambda response: response.json()["stars"],
    }
)
```

The result is meant to be a method, so its first argument (`self`) is ignored. It is called like this, and `dispatch=` is the seam that lets you swap the real `requests.request` for your own function, which is how you test without a network:

```python
class FakeResponse:
    def json(self):
        return {"stars": 3}


def fake_dispatch(method, url, **kwargs):
    print(method, url)
    return FakeResponse()


get_stars = mk_request_function(
    {
        "method": "get",
        "url_template": "https://api.example.com/repos/{owner}/{name}",
        "output_trans": lambda response: response.json()["stars"],
    },
    dispatch=fake_dispatch,
)
get_stars(
    None, owner="thor", name="x"
)  # prints "get https://api.example.com/repos/thor/x", returns 3
```

For a service described by an OpenAPI spec, `http2py.HttpClient` builds one such function per route, and `mk_cli` makes a command line from it.

## Background

Tools to create python binders to http web services. Here, we develop python data access to web content through http request such as web services or web pages.

The story is as follows: You found something on the web that you’d like to interact with.

* This could be data you’d like to have access to,
* or some actions you’d like to perform – such as search, posting an article, buying some bitcoin, etc..
* If you’re really lucky, someone’s already written a python layer to do what you want to do.
* If you’re just lucky, the resource comes with a clear interface definition that makes it easy for you to write your own python for.
* If you’re less lucky, you’ll have to decipher some bad documentation of the API, or even write your own bots, crawlers and parsers to get what you want.

We want to make that all easier for you.

What we’ll focus on for now is the fundamental common aspect of making a python layer to the http requests.

“But… the excellent [`requests` library](https://requests.readthedocs.io/en/master/) already provides the python wrapper to http!” you say. Yes, and we thank the `requests` developers for that. It is indeed an excellent package that we won’t have to write now!

We’d like to build from there, cover more annoying boilerplate, and get you closer, faster, to the functionality you actually need: Functions with the python types you’re using in your code, that responds with python objects you can directly use in your code.

The development of `requests` (including the [recommended add-ons](https://requests.readthedocs.io/en/master/community/recommended/)) could be said to be facing the metal (raw http mechanics) and building interfaces with humans in mind. By contrast, we want to face the human and build adapters to communicate with the metal. That is, in our case, the fact that http is under the hood shouldn’t even be visible (unless it needs to).

It’s in honor of the inspiration of “designing for humans” that we extend requests’ tag-line, to “requests for humans”.

# The approach

As always, we favor expressiveness, boilerplate minimization, separation of concerns, and a layered approach that incrementally transforms and enhance to get us from where we are to where we want to be.

So for py2request, where are we and where do we want to be?

**What we have**: We have some http accessible resources. For instance, a perfectly well structured API specification of a REST webservice, a very messy website, or anything in between.

**What we’d like**: A Python interface to these web stuff. That is, we want to talk python to the resources, and have it talk python back to us. Further, we want this conversation to be to the point; we don’t want to have to say more than the exact necessary, and don’t want responses containing anything but exactly what we want and how we want it. Finally, we’d like to get this with minimum effort – letting default choices be made for us, but being able to make our own choices if we want.

Is that too much to ask?

In the layered approach we’ll go from function specifications, to functions returning python Request objects, which we can then wrap further to create functions actually executing the request, getting back a Response object, and wrap further to get the final python output type.

So the objects in this pipeline are:

* Specification
* Request
* Response
* Final python object


# api.html.md

# API reference

| [`http2py`](_autosummary/http2py.html.md#module-http2py)   | Tools to make python objects that facade http requests.   |
|---------------------------------------------------------------------------|-----------------------------------------------------------|


# _autosummary/http2py.html.md

# http2py

Tools to make python objects that facade http requests.

### Modules

| [`api_pkg_maker`](_autosummary/http2py.api_pkg_maker.html.md#module-http2py.api_pkg_maker)     | Generate an installable python package from an OpenAPI specification.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                              |
|-------------------------------------------------------------------------------------------------|--------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| [`authentication`](_autosummary/http2py.authentication.html.md#module-http2py.authentication)   | Resolve credentials and build the auth callables that requests will use.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                           |
| [`cli_maker`](_autosummary/http2py.cli_maker.html.md#module-http2py.cli_maker)             | Turn an http-bound python object into a command line interface.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                    |
| [`client`](_autosummary/http2py.client.html.md#module-http2py.client)                   | The main entry point: a python object facading an http service.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                    |
| [`constants`](_autosummary/http2py.constants.html.md#module-http2py.constants)             | Content-type strings shared across the request and response machinery.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                             |
| [`decorators`](_autosummary/http2py.decorators.html.md#module-http2py.decorators)           | Response handling: map http status codes to exceptions, decode the payload.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                        |
| [`default_configs`](_autosummary/http2py.default_configs.html.md#module-http2py.default_configs) | Default output transformations used when a method spec does not supply one.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                        |
| [`example_cli`](_autosummary/http2py.example_cli.html.md#module-http2py.example_cli)         | A tiny worked example of the CLI-making tools, used by the docs and by hand.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                       |
| [`global_state`](_autosummary/http2py.global_state.html.md#module-http2py.global_state)       | A process-wide key-value store.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                    |
| [`http2py_cls`](_autosummary/http2py.http2py_cls.html.md#module-http2py.http2py_cls)         | (Http) Requests for humans                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                         |
| [`py2request`](_autosummary/http2py.py2request.html.md#module-http2py.py2request)           | Won't show the details here, but if you are used to it's not that hard, you just need to find the definition of the API, read it, figure out what part of the request you need in the URL and what you need to put in the "payload", figure out how those \_inputs_ of the request need to be formated, construct the URL and the payload according to your newly acquired knowledge of this specific API, make a web request (say with `urllib.request` or `requests`), extract the information you need from the response object (often in `.contents` or `.json()`), and often process the data further to get it in the format you can use it directly (say a list, a dict, a dataframe, a numpy array, etc.). |
| [`testing_utils`](_autosummary/http2py.testing_utils.html.md#module-http2py.testing_utils)     | Helpers for testing code that talks to an http service.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                            |
| [`util`](_autosummary/http2py.util.html.md#module-http2py.util)                       | Small general-purpose helpers: data files, dict defaults, JSON-ability checks.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                     |


# _autosummary/http2py.api_pkg_maker.html.md

# http2py.api_pkg_maker

Generate an installable python package from an OpenAPI specification.

Given a spec (or the URL of one), [`mk_api_pkg()`](_autosummary/http2py.api_pkg_maker.html.md#http2py.api_pkg_maker.mk_api_pkg) writes a small source
distribution whose functions are bound to the service’s routes.

The sdist is built by running `setup.py sdist` in a subprocess. This module
used to call `setuptools.sandbox.run_setup`, which modern setuptools no longer
ships – so merely *importing* it raised `ImportError` and the
`api-pkg-maker` console script could not start at all (i2mint/http2py#14).
The subprocess is also better behaved: `sandbox.run_setup` needed the process
to `os.chdir` into the build directory and never came back.

`setuptools` is still needed to *run* [`mk_api_pkg()`](_autosummary/http2py.api_pkg_maker.html.md#http2py.api_pkg_maker.mk_api_pkg), but it is
deliberately NOT a declared dependency of http2py: it is needed by this one
function, not by `import http2py`, and a virtualenv created by `uv` does not
ship it. `_check_build_backend()` turns its absence into an actionable
message instead of a subprocess exit code.

Nothing taken from the spec is pasted into generated source as code: the spec
is written as a JSON data file the package loads at import, and every route
name must be a plain Python identifier (i2mint/http2py#21). A spec fetched from
a server therefore cannot inject code into the package built from it.

### Module Attributes

| [`OUTPUT_DIR`](_autosummary/http2py.api_pkg_maker.html.md#http2py.api_pkg_maker.OUTPUT_DIR)   | Where built packages are written.   |
|---------------------------------------------------------------|-------------------------------------|

### Functions

| [`api_pkg_files`](_autosummary/http2py.api_pkg_maker.html.md#http2py.api_pkg_maker.api_pkg_files)([openapi_spec, openapi_url, ...])   | The source files of the package [`mk_api_pkg()`](_autosummary/http2py.api_pkg_maker.html.md#http2py.api_pkg_maker.mk_api_pkg) builds, as `{relative path: text}` (see [`mk_api_pkg()`](_autosummary/http2py.api_pkg_maker.html.md#http2py.api_pkg_maker.mk_api_pkg) for the arguments).                                                                         |
|----------------------------------------------------------------------------------------------------|-------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| [`main`](_autosummary/http2py.api_pkg_maker.html.md#http2py.api_pkg_maker.main)()                                            | Entry point for the `api-pkg-maker` console script; returns the exit code.                                                                                                                                                                                                                      |
| [`mk_api_pkg`](_autosummary/http2py.api_pkg_maker.html.md#http2py.api_pkg_maker.mk_api_pkg)([openapi_spec, openapi_url, ...])      | Build a pip installable package containing the functions to consume a running webservice application executed with py2http.                                                                                                                                                                     |
| [`object_ref`](_autosummary/http2py.api_pkg_maker.html.md#http2py.api_pkg_maker.object_ref)(obj)                                   | The dotted import path (`"module.name"`) a generated package uses to import `obj`: `obj` itself when it is a string (checked to name a callable, unless its module is not installed here: then a warning), else the path of an importable callable, checked to import back to that very object. |

### http2py.api_pkg_maker.OUTPUT_DIR *= '/home/runner/http2py/api_pkgs'*

Where built packages are written. `expanduser` rather than
`os.environ["HOME"]`: the latter is a module-import-time `KeyError` on
Windows, which would take the whole package down with it.

### http2py.api_pkg_maker.api_pkg_files(openapi_spec=None, openapi_url=None, pkg_name=None, pkg_version=None, pkg_description=None, pkg_author=None, pkg_license=None, `*`, binary_loads=None)

The source files of the package [`mk_api_pkg()`](_autosummary/http2py.api_pkg_maker.html.md#http2py.api_pkg_maker.mk_api_pkg) builds, as
`{relative path: text}` (see [`mk_api_pkg()`](_autosummary/http2py.api_pkg_maker.html.md#http2py.api_pkg_maker.mk_api_pkg) for the arguments).

* **Return type:**
  [`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)

### http2py.api_pkg_maker.main()

Entry point for the `api-pkg-maker` console script; returns the exit code.

`cw.dispatch` returns the code rather than exiting, and
`[project.scripts]` wraps this in `sys.exit(main())`.

### http2py.api_pkg_maker.mk_api_pkg(openapi_spec=None, openapi_url=None, pkg_name=None, pkg_version=None, pkg_description=None, pkg_author=None, pkg_license=None, `*`, binary_loads=None, output_dir=None)

Build a pip installable package containing the functions to consume a running
webservice application executed with py2http.

The package holds the spec as it was when built (fetched from `openapi_url`
if no `openapi_spec` is given), as a JSON file it loads at import.

* **Parameters:**
  * **openapi_spec** ([`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)) – The openapi specification for the webservice.
  * **openapi_url** ([`str`](https://docs.python.org/3/builtins/stdtypes.html#str)) – The url to fetch the openapi specification for the webservice.
  * **pkg_name** ([`str`](https://docs.python.org/3/builtins/stdtypes.html#str)) – The name of the package. If no name is provided, default to
    ‘apipkg{timestamp}’
  * **pkg_version** ([`str`](https://docs.python.org/3/builtins/stdtypes.html#str)) – The version number of the package. If no version is provided,
    default to 1.0.0
  * **pkg_description** ([`str`](https://docs.python.org/3/builtins/stdtypes.html#str)) – The description of the package.
  * **pkg_author** ([`str`](https://docs.python.org/3/builtins/stdtypes.html#str)) – The author of the package. If no author provided, default to
    ‘API Package Maker’
  * **pkg_license** ([`str`](https://docs.python.org/3/builtins/stdtypes.html#str)) – The license for the package. If no license provided, default
    to ‘Apache’
  * **binary_loads** ([`Union`](https://docs.python.org/3/library/typing.html#typing.Union)[[`str`](https://docs.python.org/3/builtins/stdtypes.html#str), [`Callable`](https://docs.python.org/3/library/collections.abc.html#collections.abc.Callable), [`None`](https://docs.python.org/3/builtins/constants.html#None)]) – How the package decodes binary (octet-stream) responses:
    an importable callable or its dotted path (`"builtins.bytes"` for the raw
    content, `"http2py.decorators.unsafe_pickle_loads"` for a fully trusted
    server). By default they raise `BinaryResponseNotDecoded`.
  * **output_dir** ([`str`](https://docs.python.org/3/builtins/stdtypes.html#str)) – Where the built `.tar.gz` is written (default `OUTPUT_DIR`).

### http2py.api_pkg_maker.object_ref(obj)

The dotted import path (`"module.name"`) a generated package uses to
import `obj`: `obj` itself when it is a string (checked to name a callable,
unless its module is not installed here: then a warning), else the path of an
importable callable, checked to import back to that very object.

```pycon
>>> object_ref(bytes)
'builtins.bytes'
>>> object_ref("http2py.decorators.unsafe_pickle_loads")
'http2py.decorators.unsafe_pickle_loads'
>>> object_ref(lambda b: b)
Traceback (most recent call last):
  ...
ValueError: Not an importable module.name path: '...<lambda>'
```

* **Return type:**
  [`str`](https://docs.python.org/3/builtins/stdtypes.html#str)


# _autosummary/http2py.authentication.html.md

# http2py.authentication

Resolve credentials and build the auth callables that requests will use.

`mk_auth()` turns an auth specification – inline values, environment
variables, or a JSON credentials file – into something the request layer can
attach to outgoing calls.

### Functions

| `mk_auth`(auth_kwargs, expected_auth_kwargs[, ...])   |    |
|-------------------------------------------------------|----|


# _autosummary/http2py.cli_maker.html.md

# http2py.cli_maker

Turn an http-bound python object into a command line interface.

Signatures are first made argparse-friendly ([`mk_argparse_friendly()`](_autosummary/http2py.cli_maker.html.md#http2py.cli_maker.mk_argparse_friendly)),
then turned into a parser by [`mk_cli()`](_autosummary/http2py.cli_maker.html.md#http2py.cli_maker.mk_cli) and run by [`dispatch_cli()`](_autosummary/http2py.cli_maker.html.md#http2py.cli_maker.dispatch_cli).

The parser is built by `cw`. Its `BY_NAME_IF_KWONLY` naming is what
reproduces the grammar this module has always produced – see
[`CLI_CONVENTION`](_autosummary/http2py.cli_maker.html.md#http2py.cli_maker.CLI_CONVENTION).

### Module Attributes

| [`CLI_CONVENTION`](_autosummary/http2py.cli_maker.html.md#http2py.cli_maker.CLI_CONVENTION)   | How the command line is derived from a signature.   |
|-------------------------------------------------------------------|-----------------------------------------------------|

### Functions

| [`dispatch_cli`](_autosummary/http2py.cli_maker.html.md#http2py.cli_maker.dispatch_cli)([openapi_spec, url, filename, ...])   | Makes a CLI parser with mk_cli and then runs it (see documentation of mk_cli)                                                                                                                   |
|-----------------------------------------------------------------------------------------------------|-------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| [`mk_argparse_friendly`](_autosummary/http2py.cli_maker.html.md#http2py.cli_maker.mk_argparse_friendly)(func)                         | Wraps a function to expose a signature that is compatible with argparse by stripping leading underscores from all keyword arguments, but does not mutate the signature of the original function |
| [`mk_cli`](_autosummary/http2py.cli_maker.html.md#http2py.cli_maker.mk_cli)([openapi_spec, url, filename, ...])         | Creates a CLI parser that exposes all of the methods of an HTTP client defined by an OpenAPI spec.                                                                                              |
| [`mk_sig_argparse_friendly`](_autosummary/http2py.cli_maker.html.md#http2py.cli_maker.mk_sig_argparse_friendly)(sig)                      | Modifies a signature to change all leading underscores in param names to trailing underscores, to ensure compatibility with argparse                                                            |
| [`register_cli_method`](_autosummary/http2py.cli_maker.html.md#http2py.cli_maker.register_cli_method)(openapi_spec, client_method)   | Creates a CLI-friendly function to instantiate an HttpClient with appropriate authentication arguments and call a particular method of the client instance                                      |

### http2py.cli_maker.CLI_CONVENTION *= Convention(naming='by_name_if_kwonly', short_flags=True, hyphenate_commands=True, hyphenate_groups=False, default_in_help=True, hints_when_declared=False, resolve_hints=False, help_from_docstring=False, decode=<function argh_decode>, egress=<function argh_egress>)*

How the command line is derived from a signature.

Every function [`register_cli_method()`](_autosummary/http2py.cli_maker.html.md#http2py.cli_maker.register_cli_method) builds has KEYWORD-ONLY parameters
only (plus `*args`/`**kwargs` on a no-argument route), because
`Sig.merge_with_sig()` is called with `kind=KO`. For that shape,
`BY_NAME_IF_KWONLY` is what reproduces the grammar this module produced
under argh: every parameter is an option, required exactly when it has no
default – `get-thing -u UID -p PID [-l LIMIT]`.

cw’s `ARGH` default (`BY_NAME_IF_HAS_DEFAULT`) would NOT: it turns a
keyword-only parameter with no default into a *positional*, so every required
API argument would silently change spelling. That is not a cw bug – it
faithfully reproduces argh’s *explicit* `BY_NAME_IF_HAS_DEFAULT` policy.
This module never selected a policy, and argh’s no-policy legacy mode is the
one that matches `BY_NAME_IF_KWONLY` here.

### http2py.cli_maker.dispatch_cli(openapi_spec='', url='', filename='', parse_yaml=False, config_filename='/home/runner/.http2py/credentials.json', `*`, binary_loads=None)

Makes a CLI parser with mk_cli and then runs it (see documentation of mk_cli)

Returns `None` when the command ran, and raises `SystemExit(2)` on a
command-line error – the same two outcomes the previous argh-based
implementation produced. `cw.run` *returns* the exit code rather than
exiting, so the non-zero case is re-raised here.

* **Return type:**
  [`None`](https://docs.python.org/3/builtins/constants.html#None)

### http2py.cli_maker.mk_argparse_friendly(func)

Wraps a function to expose a signature that is compatible with argparse by stripping leading
underscores from all keyword arguments, but does not mutate the signature of the original function

### http2py.cli_maker.mk_cli(openapi_spec='', url='', filename='', parse_yaml=False, config_filename='/home/runner/.http2py/credentials.json', `*`, binary_loads=None)

Creates a CLI parser that exposes all of the methods of an HTTP client defined by an OpenAPI spec.
Accepts either an OpenAPI spec dict, a url, or path to a local file.

* **Parameters:**
  * **openapi_spec** ([`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)) – An OpenAPI service specification
  * **url** ([`str`](https://docs.python.org/3/builtins/stdtypes.html#str)) – A URL for an OpenAPI spec that can be accessed with an HTTP GET request
  * **filename** ([`str`](https://docs.python.org/3/builtins/stdtypes.html#str)) – The path to a local file that contains an OpenAPI spec
  * **parse_yaml** ([`bool`](https://docs.python.org/3/builtins/functions.html#bool)) – A flag to indicate that the provided OpenAPI spec is in YAML format rather than JSON (default: False)
  * **config_filename** ([`str`](https://docs.python.org/3/builtins/stdtypes.html#str)) – The path to a local config file that contains authentication details for the HTTP service
    in JSON format (default: ~/.http2cli/credentials.json
  * **binary_loads** ([`Callable`](https://docs.python.org/3/library/collections.abc.html#collections.abc.Callable)) – How commands decode binary (octet-stream) responses, passed to
    `HttpClient`: `bytes` for the raw content, a decoder of your own, or
    `http2py.decorators.unsafe_pickle_loads` for a fully trusted server. By
    default such a response raises `BinaryResponseNotDecoded`.

### http2py.cli_maker.mk_sig_argparse_friendly(sig)

Modifies a signature to change all leading underscores in param names
to trailing underscores, to ensure compatibility with argparse

### http2py.cli_maker.register_cli_method(openapi_spec, client_method, expected_auth_kwargs=None, config_filename='/home/runner/.http2py/credentials.json', profile='', `*`, binary_loads=None)

Creates a CLI-friendly function to instantiate an HttpClient with appropriate authentication
arguments and call a particular method of the client instance

* **Parameters:**
  * **openapi_spec** ([`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)) – The OpenAPI spec used to make the client
  * **client_method** ([`Callable`](https://docs.python.org/3/library/collections.abc.html#collections.abc.Callable)) – The instance method to wrap
  * **expected_auth_kwargs** ([`Iterable`](https://docs.python.org/3/library/collections.abc.html#collections.abc.Iterable)[[`str`](https://docs.python.org/3/builtins/stdtypes.html#str)]) – A list of authentication kwargs that the CLI should ask for
    (defaults to empty list)
  * **config_filename** ([`str`](https://docs.python.org/3/builtins/stdtypes.html#str)) – The path to a JSON file to read for authentication kwargs
    (defaults to ~/.http2py/credentials.json)
  * **profile** ([`str`](https://docs.python.org/3/builtins/stdtypes.html#str)) – The named profile to find in the config file
  * **binary_loads** ([`Callable`](https://docs.python.org/3/library/collections.abc.html#collections.abc.Callable)) – How binary (octet-stream) responses are decoded (see
    [`mk_cli()`](_autosummary/http2py.cli_maker.html.md#http2py.cli_maker.mk_cli))


# _autosummary/http2py.client.html.md

# http2py.client

The main entry point: a python object facading an http service.

[`HttpClient`](_autosummary/http2py.client.html.md#http2py.client.HttpClient) takes an OpenAPI specification (a dict, or the URL of one)
and exposes each declared route as a normal python method.

### Classes

| [`HttpClient`](_autosummary/http2py.client.html.md#http2py.client.HttpClient)([openapi_spec, url, ...])   | A client class meant as an interface to an HTTP service with one or more routes defined with an OpenAPI spec.   |
|-----------------------------------------------------------------------------------------|-----------------------------------------------------------------------------------------------------------------|

### *class* http2py.client.HttpClient(openapi_spec=None, url=None, session_state=None, base_url=None, verify_cert=True, \*, binary_loads=None, binary_dumps=<built-in function dumps>, \*\*auth_kwargs)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

A client class meant as an interface to an HTTP service with one or more routes
defined with an OpenAPI spec.

Every route is in `client.routes` (a `{name: method}` dict), and is also an
attribute of the client (`client.<name>`) as long as its name neither starts
with `_` nor is already an attribute the client works with: a spec, possibly
served by a remote, must not be able to replace the client’s own attributes (such
as `session` or `handle_request`). A route that cannot be an attribute is
still reachable as `client.routes[name]`, and a warning says so. The purely
informational attributes (`title`, `version`, `base_url`), which the client
never reads after `__init__`, can be taken by a route.

#### refresh_login()

Renew the credentials at the refresh url, or by a login: without a refresh
url or refresh inputs, or if the refresh fails and there are login inputs.

The refresh inputs that a login does not give, such as an account name, are
taken from the login inputs.


# _autosummary/http2py.constants.html.md

# http2py.constants

Content-type strings shared across the request and response machinery.


# _autosummary/http2py.decorators.html.md

# http2py.decorators

Response handling: map http status codes to exceptions, decode the payload.

`handle_json_resp` / `handle_binary_resp` / `handle_raw_resp` wrap an
output transformation so it only ever sees a successful (2xx) response of the
expected content type. A success without a body gives `None`, without calling the
transformation: a 204 or 205, an empty body where json is expected, or an empty binary
body when there is no `loads`.

Binary (`application/octet-stream`) responses are never unpickled unless asked:
unpickling runs code chosen by whoever produced the bytes, so a spoofed or
compromised server could run code on the client. Pass `loads=` to
`handle_binary_resp` (or `binary_loads=` to `mk_request_function` /
`HttpClient`): `bytes` for the raw content, a decoder of your own, or
`unsafe_pickle_loads` if (and only if) the server is fully trusted.

```pycon
>>> class Resp:
...     status_code, content = 200, b'raw bytes'
>>> handle_binary_resp(lambda x: x, loads=bytes)(Resp())
b'raw bytes'
>>> handle_binary_resp(lambda x: x)(Resp())
Traceback (most recent call last):
  ...
http2py.decorators.BinaryResponseNotDecoded: Got a binary response but no loads=... to decode it. ...
```

### Functions

| [`check_loads`](_autosummary/http2py.decorators.html.md#http2py.decorators.check_loads)(loads)        | Validate a `loads=` / `binary_loads=` argument: `None` or a callable.   |
|----------------------------------------------------------------------------|-------------------------------------------------------------------------|
| [`unsafe_pickle_loads`](_autosummary/http2py.decorators.html.md#http2py.decorators.unsafe_pickle_loads)(data) | Unpickle `data`.                                                        |

### Exceptions

| [`BinaryResponseNotDecoded`](_autosummary/http2py.decorators.html.md#http2py.decorators.BinaryResponseNotDecoded)   | A binary response arrived, but no `loads` was given to decode it.   |
|-----------------------------------------------------------------------------|---------------------------------------------------------------------|

### *exception* http2py.decorators.BinaryResponseNotDecoded

Bases: [`ValueError`](https://docs.python.org/3/builtins/exceptions.html#ValueError)

A binary response arrived, but no `loads` was given to decode it.

### http2py.decorators.check_loads(loads)

Validate a `loads=` / `binary_loads=` argument: `None` or a callable.

`pickle.loads` itself gets a warning suggesting `unsafe_pickle_loads`.
That is advice, not a guard: any other callable (a `partial` of
`pickle.loads`, `dill.loads`, …) is trusted as given.

* **Return type:**
  [`None`](https://docs.python.org/3/builtins/constants.html#None)

### http2py.decorators.unsafe_pickle_loads(data)

Unpickle `data`. UNSAFE on anything an untrusted server can send.

Unpickling runs code chosen by whoever produced the bytes, so use this only
when the server (and the network path to it) is fully trusted. It exists so
that opting into pickled responses is explicit and visible at the call site:

```default
HttpClient(spec, binary_loads=unsafe_pickle_loads)
```

* **Return type:**
  [`Any`](https://docs.python.org/3/library/typing.html#typing.Any)


# _autosummary/http2py.default_configs.html.md

# http2py.default_configs

Default output transformations used when a method spec does not supply one.


# _autosummary/http2py.example_cli.html.md

# http2py.example_cli

A tiny worked example of the CLI-making tools, used by the docs and by hand.

### Functions

| `myfun`(a, b)   |    |
|-----------------|----|


# _autosummary/http2py.global_state.html.md

# http2py.global_state

A process-wide key-value store.

`HttpClient` does not use it: each client has its own session unless a
`session_state` is passed to share one.

### Functions

| `get_global_state`(key[, default_value])   |    |
|--------------------------------------------|----|


# _autosummary/http2py.http2py_cls.html.md

# http2py.http2py_cls

(Http) Requests for humans

### Classes

| `Http2Py`([session])   |    |
|------------------------|----|


# _autosummary/http2py.py2request.html.md

# http2py.py2request

Won’t show the details here, but if you are used to it’s not that hard,
you just need to find the definition of the API, read it, figure out what part
of the request you need in the URL and what you need to put in the “payload”,
figure out how those \_inputs_ of the request need to be formated,
construct the URL and the payload according to your newly acquired knowledge of this specific API,
make a web request (say with `urllib.request` or `requests`),
extract the information you need from the response object (often in `.contents` or `.json()`),
and often process the data further to get it in the format you can use it directly
(say a list, a dict, a dataframe, a numpy array, etc.).

And if you’re experienced, and have felt the pain of needing to reuse or adapt your code,
you’ll clean things up as soon as you figure this puzzle out.
You’ll divide your code into separate concerns, encapsulate these concerns in functions and classes,
and offer a simple, intuitive, python-like interface that reflects the simplicity
of what you’re actually doing: Just getting some data. Something like:

```text
nice_python_obj_I_can_use_directly = get_that_darn_data(query, using, my, words, values, and, defaults='here')
```

The details being hidden away, as they should.

And that’s fine. You’ve done well. Congratulate yourself, you deserve it.

Now do that again and again and again, and sometimes under the pressure of a deadline that depends on this data being acquired.

Are you enjoying yourself?

There must be a better way…

### Functions

| [`DFLT_METHOD_FUNC_FROM_METHOD_SPEC`](_autosummary/http2py.py2request.html.md#http2py.py2request.DFLT_METHOD_FUNC_FROM_METHOD_SPEC)(method_spec, \*)   | Makes function that will make http requests for you, on your own terms.                                                                            |
|-------------------------------------------------------------------------------------------------------|----------------------------------------------------------------------------------------------------------------------------------------------------|
| `add_annots_from_openapi_props`(func, ...)                                                            |                                                                                                                                                    |
| `all_necessary_fields_validator`(kwargs)                                                              |                                                                                                                                                    |
| [`check_url_template`](_autosummary/http2py.py2request.html.md#http2py.py2request.check_url_template)(url_template, \*[, ...])          | Return `url_template` if no placeholder in it, nor any of the `query_arg_names` (appended as `?name={name}` when calling), reads into an argument. |
| `default_path_to_func_name`(method, uri)                                                              |                                                                                                                                                    |
| [`extract_format_names`](_autosummary/http2py.py2request.html.md#http2py.py2request.extract_format_names)(string_template)                | Extracts the names of the fields in a string template, returning a list of strings.                                                                |
| `identity_func`(x)                                                                                    |                                                                                                                                                    |
| `mk_default_completion_validator`([dflt_kwargs])                                                      |                                                                                                                                                    |
| `mk_method_spec_from_openapi_method_spec`(...)                                                        |                                                                                                                                                    |
| `mk_param_spec_from_arg_schema`(arg[, required])                                                      |                                                                                                                                                    |
| `mk_request_func_from_openapi_spec`(path, ...)                                                        |                                                                                                                                                    |
| [`mk_request_function`](_autosummary/http2py.py2request.html.md#http2py.py2request.mk_request_function)(method_spec, \*[, ...])          | Makes function that will make http requests for you, on your own terms.                                                                            |
| [`openapi_to_py`](_autosummary/http2py.py2request.html.md#http2py.py2request.openapi_to_py)(openapi_spec[, paths, ...])            | Given an OpenAPI spec dict, returns a dict mapping function names to request functions.                                                            |
| [`raw_response_on_error`](_autosummary/http2py.py2request.html.md#http2py.py2request.raw_response_on_error)(func)                          | A useful output trans decorator that will return the raw response if the output_trans raises an error.                                             |

### Classes

| `DebugOptions`()                                                                      |                                                                                                  |
|---------------------------------------------------------------------------------------|--------------------------------------------------------------------------------------------------|
| [`Py2Request`](_autosummary/http2py.py2request.html.md#http2py.py2request.Py2Request)([method_specs, ...])      | Make a class that has methods that offer a python interface to web requests                      |
| [`UrlMethodSpecsMaker`](_autosummary/http2py.py2request.html.md#http2py.py2request.UrlMethodSpecsMaker)(url_root[, ...]) | Utility to help in making templated method_specs dicts to be used to define a Py2Request object. |

### http2py.py2request.DFLT_METHOD_FUNC_FROM_METHOD_SPEC(method_spec, \*, function_kind='method', dispatch=<function request>, verify_cert=True, binary_loads=None, binary_dumps=<built-in function dumps>)

Makes function that will make http requests for you, on your own terms.

Specify what API you want to talk to, and how you want to talk to it (and it talk back to you), and
get a function that does exactly that.

Essentially, this factory function allows you to take an API specification, specify how you want it to
relate to python objects (how to convert input arguments to API elements, and how to convert the response of
the request, for instance), and get a method that is ready to be used.

What does a method_spec contain?
Well… consider first this. The core of this code is this:

```text
request_kwargs = dict(**method_spec['request_kwargs'])  # to make a copy
...  # a bunch more code that updates request_kwargs according to other keys of method_spec
...  # ... and some other debugging hooks
r = request(**request_kwargs)  # call the request
if 'output_trans' in method_spec:  # see if there's an output_trans function
    r = method_spec['output_trans'](r)  # ... if so, use it to extract what you want from the response
return r
```

So you can do almost everything you need with one single key: `'request_kwargs'` and `'output_trans'` alone.
But there wouldn’t be as much advantage over just calling requests if that’s all there was to it,
so we offer some other special keys to cover some of the common patterns.

> - ‘method’:
> - ‘url_template’: Specify the url, but with named placeholders: Example `'http://base.com/{user}/{action}'`.
> - ‘json_arg_names’: Specify the names of arguments of the function that should be put in the json load
> - ‘debug’: ‘print_request_kwargs’ or ‘return_request_kwargs’
> - ‘input_trans’: Function applied to
> - ‘output_trans’: A function applied to response object to extract what we want to return.
> - ‘wraps’: A function whose signature we should use as the output’s function’s signature
* **Parameters:**
  * **method_spec** – Specification of how to convert arguments of the function that is being made to an http request.
  * **binary_loads** – How to decode a binary (octet-stream) response, when
    `method_spec` has no `output_trans`. `None` (the default) raises
    `BinaryResponseNotDecoded` on such a response rather than unpickling
    it; pass `bytes` for the raw content, a decoder of your own, or
    `http2py.decorators.unsafe_pickle_loads` if the server is fully trusted.
  * **binary_dumps** – How to encode the arguments of a binary request body
    (default `pickle.dumps`; see `DFLT_BINARY_DUMPS`).
* **Returns:**
  A function.

  Note:
  : I say “function”, but the function is meant to be a method, so the function has a self as first argument.
    That argument is ignored.

### *class* http2py.py2request.Py2Request(method_specs=None, method_func_from_method_spec=<function mk_request_function>, \*\*kwargs)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Make a class that has methods that offer a python interface to web requests

### *class* http2py.py2request.UrlMethodSpecsMaker(url_root, constant_url_query=None, \*\*constant_items)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Utility to help in making templated method_specs dicts to be used to define a Py2Request object.

### http2py.py2request.check_url_template(url_template, `*`, query_arg_names=())

Return `url_template` if no placeholder in it, nor any of the
`query_arg_names` (appended as `?name={name}` when calling), reads into an
argument.

A template is filled with `str.format(**arguments)`, and it may come from a spec
fetched from a server. `{a.__class__}` or `{a[0]}` would read attributes or
items of the caller’s arguments into the URL, so they are refused. Other names,
such as OpenAPI’s hyphenated `{user-id}`, are fine.

```pycon
>>> check_url_template('http://h/u/{user-id}?q={q}')
'http://h/u/{user-id}?q={q}'
>>> check_url_template('http://h/{a.__init__.__globals__}')
Traceback (most recent call last):
  ...
ValueError: URL template placeholder '{a.__init__.__globals__}' reads into an argument
```

* **Return type:**
  [`str`](https://docs.python.org/3/builtins/stdtypes.html#str)

### http2py.py2request.extract_format_names(string_template)

Extracts the names of the fields in a string template, returning a list of
strings.

```pycon
>>> string_template = "Hello, {name}! You are {age} years old."
>>> extract_format_names(string_template)
('name', 'age')
```

### http2py.py2request.mk_request_function(method_spec, \*, function_kind='method', dispatch=<function request>, verify_cert=True, binary_loads=None, binary_dumps=<built-in function dumps>)

Makes function that will make http requests for you, on your own terms.

Specify what API you want to talk to, and how you want to talk to it (and it talk back to you), and
get a function that does exactly that.

Essentially, this factory function allows you to take an API specification, specify how you want it to
relate to python objects (how to convert input arguments to API elements, and how to convert the response of
the request, for instance), and get a method that is ready to be used.

What does a method_spec contain?
Well… consider first this. The core of this code is this:

```text
request_kwargs = dict(**method_spec['request_kwargs'])  # to make a copy
...  # a bunch more code that updates request_kwargs according to other keys of method_spec
...  # ... and some other debugging hooks
r = request(**request_kwargs)  # call the request
if 'output_trans' in method_spec:  # see if there's an output_trans function
    r = method_spec['output_trans'](r)  # ... if so, use it to extract what you want from the response
return r
```

So you can do almost everything you need with one single key: `'request_kwargs'` and `'output_trans'` alone.
But there wouldn’t be as much advantage over just calling requests if that’s all there was to it,
so we offer some other special keys to cover some of the common patterns.

> - ‘method’:
> - ‘url_template’: Specify the url, but with named placeholders: Example `'http://base.com/{user}/{action}'`.
> - ‘json_arg_names’: Specify the names of arguments of the function that should be put in the json load
> - ‘debug’: ‘print_request_kwargs’ or ‘return_request_kwargs’
> - ‘input_trans’: Function applied to
> - ‘output_trans’: A function applied to response object to extract what we want to return.
> - ‘wraps’: A function whose signature we should use as the output’s function’s signature
* **Parameters:**
  * **method_spec** – Specification of how to convert arguments of the function that is being made to an http request.
  * **binary_loads** – How to decode a binary (octet-stream) response, when
    `method_spec` has no `output_trans`. `None` (the default) raises
    `BinaryResponseNotDecoded` on such a response rather than unpickling
    it; pass `bytes` for the raw content, a decoder of your own, or
    `http2py.decorators.unsafe_pickle_loads` if the server is fully trusted.
  * **binary_dumps** – How to encode the arguments of a binary request body
    (default `pickle.dumps`; see `DFLT_BINARY_DUMPS`).
* **Returns:**
  A function.

  Note:
  : I say “function”, but the function is meant to be a method, so the function has a self as first argument.
    That argument is ignored.

### http2py.py2request.openapi_to_py(openapi_spec, paths=None, \*, path_to_func_name=<function default_path_to_func_name>, servers=None, default_server_url='http://localhost:8000', binary_loads=None, binary_dumps=<built-in function dumps>)

Given an OpenAPI spec dict, returns a dict mapping function names to request functions.
The `servers` argument overrides or provides a default for the OpenAPI servers field.
`binary_loads` / `binary_dumps` are passed to `mk_request_function`.

* **Return type:**
  [`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)[[`str`](https://docs.python.org/3/builtins/stdtypes.html#str), [`Callable`](https://docs.python.org/3/library/collections.abc.html#collections.abc.Callable)]

### http2py.py2request.raw_response_on_error(func)

A useful output trans decorator that will return the raw response if the output_trans raises
an error.
The response object will also contain the error that was raised,
in the response.output_trans_error attribute.


# _autosummary/http2py.testing_utils.html.md

# http2py.testing_utils

Helpers for testing code that talks to an http service.

[`MockHttpClient`](_autosummary/http2py.testing_utils.html.md#http2py.testing_utils.MockHttpClient) answers without touching the network, and
`mk_unit_tests()` generates test stubs from a client’s bound methods.

### Functions

| `mk_unit_tests`(client)   |    |
|---------------------------|----|

### Classes

| [`MockHttpClient`](_autosummary/http2py.testing_utils.html.md#http2py.testing_utils.MockHttpClient)([openapi_spec, ...])   |    |
|----------------------------------------------------------------------------------------|----|

### *class* http2py.testing_utils.MockHttpClient(openapi_spec=None, session_state=None, url=None, \*\*auth_kwargs)

Bases: [`HttpClient`](_autosummary/http2py.client.html.md#http2py.client.HttpClient)


# _autosummary/http2py.util.html.md

# http2py.util

Small general-purpose helpers: data files, dict defaults, JSON-ability checks.

Also holds the friendly `ModuleNotFoundError` messages used to point a user at
the right install when an optional dependency is missing.

### Functions

| [`add_defaults`](_autosummary/http2py.util.html.md#http2py.util.add_defaults)(d, dflts)   | Adds defaults to every (mapping) value of every item of d   |
|---------------------------------------------------------------------------|-------------------------------------------------------------|
| `is_jsonable`(x)                                                          |                                                             |

### Classes

| `I2mintModuleNotFoundErrorNiceMessage`()   |    |
|--------------------------------------------|----|
| `ModuleNotFoundErrorNiceMessage`()         |    |

### http2py.util.add_defaults(d, dflts)

Adds defaults to every (mapping) value of every item of d


# about-this-build.html.md

# About this build

This documentation was built on **2026-12-24 08:43 UTC** from commit a10a683 on branch master, for **http2py 0.1.48** (from pyproject.toml).

#### WARNING
The documentation and the package may be misaligned:

- The documented version (0.1.48) is ahead of the latest release on PyPI (0.1.47): these docs describe unreleased code.

## Source

|                     |                                          |
|---------------------|------------------------------------------|
| Commit              | a10a68306b4761f97f017d87f4b36c1bc0126ed5 |
| Branch              | master                                   |
| Tags at this commit | 0.1.48                                   |
| Working tree        | clean                                    |
| Remote              | https://github.com/i2mint/http2py        |

## Continuous integration

|              |                                                                               |
|--------------|-------------------------------------------------------------------------------|
| Repository   | i2mint/http2py                                                                |
| Run          | 51547852051                                                                   |
| Ref          | refs/heads/master                                                             |
| Event commit | ffbf66845df601b2cd0af84876b60d9e39de2c10 (in the history of the built commit) |

## Tools

|          |         |
|----------|---------|
| epythet  | 0.2.32  |
| Sphinx   | 9.1.1   |
| docutils | 0.22.4  |
| Python   | 3.12.16 |

## Configuration as resolved

|               |                           |
|---------------|---------------------------|
| theme         | auto (Sphinx theme furo)  |
| accent        | #466400                   |
| api_generator | autosummary               |
| ignore        | tests/, scrap/, examples/ |
| agent_outputs | true                      |
| aggregates    | md                        |
| ai_artifacts  | true                      |

## Package on PyPI

Latest release: 0.1.47, older than the documented version (0.1.48).

## Reproduce

```bash
git clone https://github.com/i2mint/http2py && cd http2py
git checkout a10a68306b4761f97f017d87f4b36c1bc0126ed5
pip install "epythet==0.2.32"
epythet quickstart . --ignore tests/ scrap/ examples/
```

The same data, for machines: build_info.json (schema version 1).


