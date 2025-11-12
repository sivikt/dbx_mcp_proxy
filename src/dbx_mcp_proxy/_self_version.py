import importlib.metadata


try:
    __version__ = importlib.metadata.version("dbx_mcp_proxy")
except importlib.metadata.PackageNotFoundError:
    # fallback for development mode
    __version__ = "0.0.0"
