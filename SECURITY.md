# Security

## Policy

This is a client library. It does not store or transmit sensitive data directly.

## Scope

- API credentials are handled via environment variables
- No hardcoded secrets
- Secure defaults for all connections
- Certificate verification enabled by default

## Reporting

If you find a security issue, please contact Cherry directly through GitHub.

## Best Practices

- Never commit `.env` files
- Use environment variables for configuration
- Validate all inputs
- Handle errors gracefully without leaking information
