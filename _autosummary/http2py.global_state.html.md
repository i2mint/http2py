# http2py.global_state

A process-wide key-value store.

`HttpClient` does not use it: each client has its own session unless a
`session_state` is passed to share one.

### Functions

| `get_global_state`(key[, default_value])   |    |
|--------------------------------------------|----|
