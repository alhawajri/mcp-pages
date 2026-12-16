# MCP Pages · 0.1.0

Before comparing two tool inventories, check that each walk followed its continuations. This small offline diagnostic takes a reduced record from one MCP tools/list session. No dependencies beyond Python 3.10+. MIT.

Extract the archive, open a terminal in its root and run each command separately. No installation or server is required.

    python pages.py short.json
    python pages.py complete.json
    python test_pages.py

The first prints "page 1: missing continuation" to stderr (exit 1). The second prints {"pages": 2, "tools": 3} (exit 0). Exit 2 reports unreadable or malformed input, including duplicate JSON keys. Output omits names, tokens and paths.

## Make a fixture

Use approved synthetic data or construct the array in memory while testing your client. For each successful request in order, keep only the request params.cursor if present, result.tools mapped to name strings, and result.nextCursor if present. Replace each distinct cursor with a consistent fictional string and each name with a consistent nonempty alias before writing. Never save actual cursors, credentials or raw logs. Do not infer the request cursor from the previous response. That hides skipped requests.

Use a UTF-8 JSON array up to 1 MiB. Omit absent fields. An empty cursor string counts as present. See complete.json. Split retries and different servers or permission contexts into separate clean traversals. Check the first flagged page against the client loop before interpreting a missing tool. Repeated names or continuations are review signals and can reflect changing state.

This checks continuity in supplied records only. A dropped nextCursor field, changing inventory, incomplete instrumentation or incorrect authorization context can still produce exit 0. No transport, schema validation, server compliance or safety assessment. Tested with fictional fixtures only.

[Pagination rules](https://modelcontextprotocol.io/specification/2025-11-25/server/utilities/pagination) · [Tool listing](https://modelcontextprotocol.io/specification/2025-11-25/server/tools)
