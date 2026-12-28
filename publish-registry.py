"""Read the registered Supplier Feeds release. Publishing is disabled."""
import argparse
import hashlib
import json
from pathlib import Path
from urllib.request import HTTPRedirectHandler, Request, build_opener

RECORD = "https://registry.modelcontextprotocol.io/v0.1/servers/ai.contentsweep%2Fsupplier-feeds/versions/1.1.1"
REGISTERED_SHA256 = "eec7e944b39baeb14badbe693564cdaf2418c2ba2e5d9f203495acc8e4dc6256"
REPOSITORY = {"source": "github", "url": "https://github.com/SameagolStudios/supplier-feed-examples"}


class Direct(HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def verify_record(record, server):
    if record["_meta"]["io.modelcontextprotocol.registry/official"]["status"] != "active":
        raise ValueError("Registered release is inactive")
    registered = record["server"]
    data = json.dumps(registered, sort_keys=True, separators=(",", ":")).encode()
    if hashlib.sha256(data).hexdigest() != REGISTERED_SHA256:
        raise ValueError("Registry metadata changed. Review this release before proceeding.")
    # The immutable listing predates the repository transfer.
    if server != {**registered, "repository": REPOSITORY}:
        raise ValueError("Only the reviewed repository transfer is allowed")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--verify-only", action="store_true", required=True)
    parser.add_argument("--server", type=Path, default=Path("server.json"))
    args = parser.parse_args()
    server = json.loads(args.server.read_text(encoding="utf-8"))
    request = Request(RECORD, headers={"User-Agent": "SameagolStudios-Release/1.0"})
    with build_opener(Direct()).open(request, timeout=25) as response:
        if response.status != 200:
            raise ValueError("Unavailable release")
        record = json.loads(response.read(65536))
    verify_record(record, server)
    print(json.dumps({"state": "verified", "url": RECORD, "version": server["version"]}))


if __name__ == "__main__":
    main()
