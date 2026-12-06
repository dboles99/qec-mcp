"""qec-mcp: a stdio MCP server for teaching quantum error correction."""
from mcp.server.mcpserver import MCPServer
from mcp.server.mcpserver.exceptions import ToolError

from qec import codes

mcp = MCPServer("qec-mcp", instructions="Teach quantum error correction with repetition-3 and rotated-surface-3.")


def _call(fn, *args):
    """Run a qec function; bad input becomes a ToolError so the client sees the message, not a crash."""
    try:
        return fn(*args)
    except ValueError as exc:
        raise ToolError(str(exc)) from exc


@mcp.tool()
def stabilizers(code: str) -> list[str]:
    """Stabilizer generators of a code ("repetition-3" or "rotated-surface-3") as Pauli strings."""
    return _call(codes.stabilizers, code)


@mcp.tool()
def syndrome(code: str, error: str) -> list[int]:
    """Syndrome of a Pauli error such as "IXI": bit i is 1 if the error anticommutes with generator i."""
    return _call(codes.syndrome, code, error)


@mcp.tool()
def decode(code: str, syndrome: list[int]) -> dict:
    """Minimum-weight correction (lookup table) for a syndrome."""
    return _call(codes.decode, code, syndrome)


@mcp.tool()
def decode_check(code: str, error: str) -> dict:
    """Apply an error, measure, decode, and report whether a logical error remains."""
    return _call(codes.decode_check, code, error)


def main():
    mcp.run()


if __name__ == "__main__":
    main()
