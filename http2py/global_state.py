"""A process-wide key-value store.

``HttpClient`` does not use it: each client has its own session unless a
``session_state`` is passed to share one.
"""

from requests import request, Session

_global_state = {}


def get_global_state(key, default_value=None):
    value = _global_state.get(key, default_value)
    if value == default_value and default_value:
        _global_state[key] = value
    return value
