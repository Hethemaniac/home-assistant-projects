"""Read-only stdio demonstration with synthetic inputs. No Home Assistant dependency."""
from mcp.server.fastmcp import FastMCP
from diagnostics import phase_example, battery_example, weekly_example

server = FastMCP("Hemanlab synthetic diagnostics")


@server.tool()
def phase_diagnostics() -> dict[str, object]:
    """Synthetic phase peaks, estimated contributions and sample coverage."""
    return dict(synthetic=True, result=phase_example())


@server.tool()
def battery_diagnostics() -> dict[str, object]:
    """Illustrate why an idle battery and grid imports can coexist."""
    return dict(synthetic=True, result=battery_example())


@server.tool()
def weekly_diagnostics() -> dict[str, object]:
    """Compare synthetic daily consumption against a robust baseline."""
    return dict(synthetic=True, result=weekly_example())


if __name__ == "__main__":
    server.run(transport="stdio")
