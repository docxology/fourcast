# Maintaining interface documentation

Verify route and status changes against [the handler](../../src/fourcast/server.py)
and [the desk tests](../../tests/test_console.py). Check the installed command
names in [pyproject.toml](../../pyproject.toml) and MCP tool behavior against
[the stdio server](../../src/fourcast/mcp_server.py). Preserve the distinctions
between public examples, local bindings, read-only inspection, and controlling OBS.
