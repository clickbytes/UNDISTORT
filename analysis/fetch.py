"""Acquire public CAMELS catalogue files and keep their checksum register.

Only development sets are fetchable. The sets reserved for a confirmatory test
(see docs/DATA-MANIFEST.md) are refused by name, so that no script can open them
by accident. Files land in data/external/ (ignored by Git) and are registered in
data/inputs.tsv. A file whose checksum differs from the register is an error.
"""
import argparse
import hashlib
import sys
import threading
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "external" / "camels"
REGISTER = ROOT / "data" / "inputs.tsv"
SERVER = "https://users.flatironinstitute.org/~camels/"
AGENT = {"User-Agent": "research-client/1.0"}
SUITES = ("IllustrisTNG", "SIMBA", "Astrid")
TREES = ("SubLink_gal", "SubLink")
SEALED = ("L50n512", "LH", "SB28", "SB35")
CHUNK_BYTES = 8 << 20
CHUNK_SECONDS = 40
_lock = threading.Lock()


def tree_path(tree, suite, box):
    """Server-relative path of one cosmic-variance tree file."""
    if tree not in TREES or suite not in SUITES or not 0 <= box <= 26:
        raise ValueError(f"not a development input: {tree}/{suite}/CV_{box}")
    return f"{tree}/{suite}/CV/CV_{box}/tree_extended.hdf5"


def guard(relative):
    if any(part in SEALED for part in relative.split("/")):
        raise ValueError(f"sealed confirmatory set, not fetchable: {relative}")


def digest(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def read_register(path=REGISTER):
    rows = {}
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        if line and not line.startswith("#"):
            name, source, version, size, checksum = line.split("\t")
            rows[name] = (source, version, int(size), checksum)
    return rows


def write_register(rows, path=REGISTER):
    head = [x for x in Path(path).read_text(encoding="utf-8").splitlines() if x.startswith("#")]
    body = ["\t".join([k, v[0], v[1], str(v[2]), v[3]]) for k, v in sorted(rows.items())]
    Path(path).write_text("\n".join(head + body) + "\n", encoding="utf-8", newline="\n")


def local_path(relative):
    return DATA / relative


def remote_header(url):
    request = urllib.request.Request(url, headers=AGENT, method="HEAD")
    with urllib.request.urlopen(request, timeout=60) as response:
        return int(response.headers["Content-Length"]), response.headers.get("Last-Modified")


def chunk(url, start, end):
    """One byte range; a stalled or trickling connection is abandoned and retried."""
    request = urllib.request.Request(url, headers={**AGENT, "Range": f"bytes={start}-{end}"})
    began, blocks = time.monotonic(), []
    with urllib.request.urlopen(request, timeout=30) as response:
        if response.status != 206:
            raise RuntimeError("server ignored the range request")
        for block in iter(lambda: response.read(1 << 16), b""):
            blocks.append(block)
            if time.monotonic() - began > CHUNK_SECONDS:
                raise TimeoutError("slow connection")
    data = b"".join(blocks)
    if len(data) != end - start + 1:
        raise RuntimeError("short range")
    return data


def download(url, target):
    """Fetch to a .part file in ranges, resuming after interruption."""
    size, modified = remote_header(url)
    partial = target.with_suffix(".part")
    done = partial.stat().st_size if partial.exists() else 0
    failures = 0
    with open(partial, "ab") as out:
        while done < size:
            end = min(size, done + CHUNK_BYTES) - 1
            try:
                data = chunk(url, done, end)
            except (OSError, RuntimeError) as error:
                failures += 1
                if failures > 40:
                    raise RuntimeError(f"giving up on {url}: {error}") from error
                time.sleep(min(30, 2 * failures))
                continue
            out.write(data)
            out.flush()
            done += len(data)
            failures = 0
    if partial.stat().st_size != size:
        raise RuntimeError(f"wrong length after download: {url}")
    partial.replace(target)
    return modified


def fetch(relative):
    """Download one file if absent, then verify it against the register."""
    guard(relative)
    target = local_path(relative)
    name = target.relative_to(ROOT).as_posix()
    with _lock:
        known = read_register().get(name)
    modified = None
    if not target.exists():
        target.parent.mkdir(parents=True, exist_ok=True)
        modified = download(SERVER + relative, target)
    checksum, size = digest(target), target.stat().st_size
    if known:
        if (size, checksum) != known[2:]:
            raise RuntimeError(f"input differs from the register: {name}")
        return name, "verified"
    if modified is None:
        modified = remote_header(SERVER + relative)[1]
    with _lock:
        rows = read_register()
        rows[name] = (SERVER + relative, f"upstream {modified}", size, checksum)
        write_register(rows)
    return name, "registered"


def parse_boxes(text):
    boxes = []
    for part in text.split(","):
        low, _, high = part.partition("-")
        boxes.extend(range(int(low), int(high or low) + 1))
    return boxes


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tree", choices=TREES, default="SubLink_gal")
    parser.add_argument("--suite", choices=SUITES, required=True)
    parser.add_argument("--boxes", default="0-26")
    parser.add_argument("--jobs", type=int, default=4)
    args = parser.parse_args(argv)
    names = [tree_path(args.tree, args.suite, b) for b in parse_boxes(args.boxes)]
    with ThreadPoolExecutor(max_workers=args.jobs) as pool:
        for name, status in pool.map(fetch_if_published, names):
            print(status, name, flush=True)
    return 0


def fetch_if_published(relative):
    """A file the server does not publish is reported, not treated as downloaded."""
    try:
        return fetch(relative)
    except urllib.error.HTTPError as error:
        if error.code != 404:
            raise
        return relative, "unavailable (404)"


if __name__ == "__main__":
    sys.exit(main())
