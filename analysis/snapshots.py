"""Write analysis/snapshots.json from the headers of the public group catalogues.

Reads only the Header of each CV_0 group file with HTTP range requests. The tree
files index snapshots 0..N-1 in the order of the catalogue files; the pilot
verifies that mapping against catalogue masses before any use.
"""
import io
import json
import re
import urllib.request
from pathlib import Path

import h5py

SERVER = "https://users.flatironinstitute.org/~camels/FOF_Subfind/{}/L25n256/CV/CV_0/"
AGENT = {"User-Agent": "research-client/1.0"}
OUT = Path(__file__).with_name("snapshots.json")


def open_url(url, **headers):
    return urllib.request.urlopen(urllib.request.Request(url, headers={**AGENT, **headers}), timeout=120)


class RangeFile(io.RawIOBase):
    """Read-only seekable view of a remote file, fetched in 64 KiB blocks."""

    def __init__(self, url, block=1 << 16):
        self.url, self.pos, self.block, self.cache = url, 0, block, {}
        with urllib.request.urlopen(urllib.request.Request(url, headers=AGENT, method="HEAD"), timeout=120) as r:
            self.size = int(r.headers["Content-Length"])

    def seekable(self):
        return True

    def readable(self):
        return True

    def tell(self):
        return self.pos

    def seek(self, offset, whence=0):
        self.pos = offset + (0 if whence == 0 else self.pos if whence == 1 else self.size)
        return self.pos

    def readinto(self, buffer):
        n = max(0, min(len(buffer), self.size - self.pos))
        out = bytearray()
        while len(out) < n:
            index, offset = divmod(self.pos + len(out), self.block)
            if index not in self.cache:
                end = min(self.size, (index + 1) * self.block) - 1
                with open_url(self.url, Range=f"bytes={index * self.block}-{end}") as r:
                    if r.status != 206:
                        raise RuntimeError("server ignored the range request")
                    self.cache[index] = r.read()
            out += self.cache[index][offset:offset + n - len(out)]
        buffer[:n] = out
        self.pos += n
        return n


def main():
    table = {"source": SERVER, "suites": {}}
    for suite in ("IllustrisTNG", "SIMBA", "Astrid"):
        with open_url(SERVER.format(suite)) as r:
            html = r.read().decode()
        names = sorted(set(re.findall(r'href="(groups_(\d+)\.hdf5)"', html)), key=lambda x: int(x[1]))
        rows = []
        for name, number in names:
            with h5py.File(RangeFile(SERVER.format(suite) + name), "r") as f:
                header = f["Header"].attrs
                rows.append({"file": int(number), "redshift": round(float(header["Redshift"]), 6)})
                cosmology = {k: float(header[k]) for k in ("HubbleParam", "Omega0", "OmegaLambda", "BoxSize")}
        table["suites"][suite] = {"cosmology": cosmology, "snapshots": rows}
        print(suite, len(rows), cosmology)
    OUT.write_text(json.dumps(table, indent=1) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
