from mcp.server.fastmcp import FastMCP
from catalog import discover,verify_batch
mcp=FastMCP('ASTRA')
@mcp.tool()
def discover_models() -> list[dict]:
    return discover()
@mcp.tool()
def verify_models(models:list[dict]) -> dict:
    return verify_batch(models)
if __name__=='__main__': mcp.run(transport='stdio')
