
from fastmcp import FastMCP
from fastmcp.mcp_config import MCPConfig

from ._cfg import config
from ._dbx_auth import DatabricksAuth


print("Creating proxy for the next servers:")
print(f"{config["dbx_mcp_servers"]}")


def create_mcp_servers_config(dbx_mcp_servers_info) -> MCPConfig:
    mcp_servers_config = {
        "mcpServers": {}
    }

    for srv in dbx_mcp_servers_info.keys():
        mcp_servers_config["mcpServers"][srv] = {
            "url": dbx_mcp_servers_info[srv]["url"],
            "transport": "http",
            "auth": DatabricksAuth()
        }

    return MCPConfig.from_dict(mcp_servers_config)


proxy = FastMCP.as_proxy(
    create_mcp_servers_config(config["dbx_mcp_servers"]),
    name="Databricks MCP servers proxy"
)


def run():
    proxy.run(transport="http", host=config["host"], port=config["port"])

if __name__ == "__main__":
    run()
