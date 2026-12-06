# qec-mcp

A small MCP server for teaching quantum error correction. It knows two codes:

- `repetition-3`: the 3-qubit bit-flip code (checks `ZZI`, `IZZ`). It corrects one X error, but Z errors pass
  through unseen and flip the logical qubit.
- `rotated-surface-3`: the [[9,1,3]] rotated surface code on a 3x3 grid (4 X-type and 4 Z-type checks).
  It corrects any single X, Y or Z error.

Errors are Pauli strings, one letter per qubit (`I`, `X`, `Y`, `Z`), qubit 0 first. On the surface code the
qubits are numbered row by row: `0 1 2 / 3 4 5 / 6 7 8`.

## Tools

| Tool | Input | Output |
|---|---|---|
| `stabilizers` | `code` | the stabilizer generators |
| `syndrome` | `code`, `error` | one bit per generator |
| `decode` | `code`, `syndrome` | `correction` (minimum weight, from a lookup table) and its `weight` |
| `decode_check` | `code`, `error` | `syndrome`, `correction`, `residual`, `logical_error` |

Try `decode_check("rotated-surface-3", "IIIIYIIII")` (corrected, `logical_error` false) and
`decode_check("repetition-3", "ZII")` (not detected, `logical_error` true).

## Run

```sh
python -m venv .venv
.venv/bin/pip install -e .        # Windows: .venv\Scripts\pip install -e .
.venv/bin/qec-mcp                 # stdio server; or: python server.py
```

## Register in an MCP client

Claude Code:

```sh
claude mcp add qec -- /path/to/qec-mcp/.venv/bin/qec-mcp
```

Any client that takes JSON config:

```json
{
  "mcpServers": {
    "qec": { "command": "/path/to/qec-mcp/.venv/bin/qec-mcp" }
  }
}
```
