# Mermicorn Client

Synchronous, standard-library Python client for the Mermicorn platform's existing service interfaces: coins, vehicles, deals, champions, products, search, exports, teams and AI.

## Install and use

```sh
python -m pip install -e .
python -m pytest -q
```

Supply the base URL of an authorized compatible API and its own API key via the supported configuration or environment. The package defaults to localhost for development. Do not commit credentials.

```python
from mermicorn_client import MermicornClient

client = MermicornClient()  # MERMICORN_API_URL / MERMICORN_API_KEY
health = client.health()
results = client.search.search("collectibles")
```

The current transport sends JSON request bodies with Python's real HTTP library, encodes search parameters and CSV path components, and normalizes trailing slashes. The shared request methods return the existing JSON error envelope; non-JSON HTTP errors return the status and a generic message. Collection lists and CSV exports now raise `MermicornReadError` on HTTP, transport, or invalid-response failures. Successful empty results remain `[]` or `""`. Catch this exception explicitly; it exposes `operation`, `reason`, and optional HTTP `status`. Other JSON request methods retain their existing error envelopes.

Local acceptance evidence: nine new real loopback HTTP regressions pass, including all five resource write methods, empty JSON objects, query and path encoding, and non-JSON HTTP failures. The additional read-contract suite exercises 15 real HTTP cases, including legitimate empty results and explicit failure handling. This proves the client transport with a controlled compatible HTTP service, not a live production API, external transactions, or PyPI publication. See [STATUS.md](STATUS.md).
