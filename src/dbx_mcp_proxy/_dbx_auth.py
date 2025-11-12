from datetime import (
    datetime as dt,
    UTC as UTC_tz
)

import json
import subprocess
import sys
from typing import Any, Generator

import httpx
from httpx import Request, Response

from . import _cfg


def exec_sh(cmd, stream_to_stdout=False):
    ps = subprocess.Popen(
        cmd,
        shell=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
        text=True
    )

    out, err = None, None

    if not stream_to_stdout:
        out, err = ps.communicate()
    else:
        # communicate and read answers
        for line in ps.stdout:
            sys.stdout.write(line)
            sys.stderr.flush()
        ps.wait()

    if ps.returncode > 0:
        print(f'Command "{cmd}" failed with exit code {ps.returncode}{": " + err if err else ""}')
        raise Exception('Failure during execution of exec_sh() command')
    else:
        return out


def _get_dbx_token(host: str) -> dict[str, Any]:
    """Returns
    {"access_token": str, "token_type": str, "expiry": datetime}
    """
    print(f"requesting access token for {host}")
    tok_info_str = exec_sh(f"databricks auth token --host https://{host} --output json")
    tok_info = json.loads(tok_info_str)
    tok_info["expiry"] = dt.fromisoformat(tok_info["expiry"]).astimezone(UTC_tz)
    return tok_info


class DatabricksAuth(httpx.Auth):
    def __init__(self) -> None:
        self._tokens_cache = {}

    def auth_flow(self, request: Request) -> Generator[Request, Response, None]:
        yield self.do_auth(request)

    def do_auth(self, request: Request) -> Request:
        token = self._get_token()
        request.headers["Authorization"] = f"Bearer {token}"
        return request

    def _get_token(self) -> str:
        token = None

        if _cfg.config["dbx_host"] in self._tokens_cache:
            now = dt.now(UTC_tz)
            token_info = self._tokens_cache[_cfg.config["dbx_host"]]
            if token_info["expiry"] > now:
                token = token_info["access_token"]

        if not token:
            token_info = _get_dbx_token(host=_cfg.config['dbx_host'])
            self._tokens_cache[_cfg.config["dbx_host"]] = token_info
            token = token_info["access_token"]

        return token
