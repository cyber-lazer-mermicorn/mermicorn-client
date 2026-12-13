# Architecture

## Existing client structure

- Pure Python synchronous HTTP client; no third-party runtime dependencies.
- Shared configuration for service base URL, API key and timeout; existing per-operation timeout behavior is preserved.
- Resource clients for coins, vehicles, deals, champions and products, plus search, export, team and AI clients.
- JSON requests and responses use the standard library. Request bodies use the HTTP library's `data` parameter; query and export path components are encoded.

## Integration boundary

The client preserves its existing endpoint paths and public method signatures. It does not own the service implementation. A production binding must verify the authorized server's actual route, authentication, payload and response contract before use. The private operations control plane is not assumed to implement these product routes.

## Proof and remaining work

Real loopback HTTP tests exercise request bytes, the API-key header, encoded inputs, success response parsing and HTTP error behavior. Provider-side route/auth compatibility, failure semantics for list/CSV convenience methods, and distribution are separate remaining steps. Do not describe local transport tests as live provider integration.
