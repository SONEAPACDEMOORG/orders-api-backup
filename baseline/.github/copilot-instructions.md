# Review standards for this repository

When reviewing pull requests, check these first and label anything that breaks them as High severity:

- Every endpoint that takes an order ID must check that the caller owns the order. Return 404 otherwise.
- SQL must use parameterised queries. Never build SQL with f-strings or string concatenation.
- Request input must be validated with `orders.validate_order()` before it is stored.
- No API keys, tokens or passwords in code. Read them from environment variables.
- Never log customer email addresses, card details or secrets. Log order IDs instead.
- Parse untrusted YAML with `yaml.safe_load`, never `yaml.load`.
- Debug mode must be off unless `FLASK_DEBUG=1` is set.
- Every security fix needs a test that fails before the fix and passes after it.
