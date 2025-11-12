from types import MappingProxyType
import os
import socket

from . import _self_version


class ReadOnlyMap():
    def __init__(self, mapping):
        self._proxy = MappingProxyType(mapping)

    def __getitem__(self, key):
        return self._proxy[key]

    def __iter__(self):
        return iter(self._proxy)

    def __len__(self):
        return len(self._proxy)

    def keys(self):
        return self._proxy.keys()


class MaskedReadOnlyMap(ReadOnlyMap):
    def __repr__(self):
        return f"<MaskedReadOnlyMap with keys: {list(self.keys())}>"
    def __str__(self):
        return {k: "****" for k in self.keys()}.__str__()


def _create_config():
    app_base_path = os.environ.get("MCP_PROXY_SERVING_BASE_PATH", "").strip()
    app_base_path = app_base_path if app_base_path else "/"

    dbx_host = os.environ.get('DATABRICKS_HOSTNAME', "company.cloud.databricks.com")

    dbx_mcp_servers = ReadOnlyMap({
        "system_ai": ReadOnlyMap({
            "url": f"https://{dbx_host}/api/2.0/mcp/functions/system/ai"
        })
    })

    return ReadOnlyMap(dict(
        logging_level = os.getenv("MCP_PROXY_LOGGING_LEVEL", "DEBUG"),
        host=os.getenv("MCP_PROXY_HOST", "0.0.0.0"),
        port=int(os.getenv("MCP_PROXY_PORT", "8000")),
        serving_base_path = app_base_path,
        service_version = _self_version.__version__,
        service_hostname = os.environ.get('HOSTNAME', socket.gethostname()),
        dbx_host=dbx_host,
        dbx_mcp_servers = dbx_mcp_servers
    ))


config = _create_config()
