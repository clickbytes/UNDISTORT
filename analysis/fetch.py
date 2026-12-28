"""Acquire public CAMELS catalogue files and keep their checksum register.

Only development sets are fetchable. The sets reserved for a confirmatory test
(see docs/DATA-MANIFEST.md) are refused by name, so that no script can open them
by accident. Files land in data/external/ (ignored by Git) and are registered in
data/inputs.tsv. A file whose checksum differs from the register is an error.

Only the columns the analysis reads (`camels.FIELDS`, under a quarter of the
bytes) are kept, in `tree_columns.hdf5`. They are cut from a local full tree if
one is present and otherwise read from the server with range requests; both
routes write the same file.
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


def columns_path(relative):
    """Local column subset of one server tree file."""
    return local_path(relative).with_name("tree_columns.hdf5")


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


def read_range(url, start, end):
    """Bytes start..end inclusive, in bounded chunks with retries."""
    parts, done, failures = [], start, 0
    while done <= end:
        try:
            data = chunk(url, done, min(end, done + CHUNK_BYTES - 1))
        except (OSError, RuntimeError) as error:
            if isinstance(error, urllib.error.HTTPError) and error.code == 404:
                raise
            failures += 1
            if failures > 40:
                raise RuntimeError(f"giving up on {url}: {error}") from error
            time.sleep(min(30, 2 * failures))
            continue
        parts.append(data)
        done += len(data)
        failures = 0
    return b"".join(parts)


def remote_columns(url):
    """The needed datasets of a remote HDF5 file with contiguous storage."""
    import h5py
    import numpy as np
    from camels import FIELDS
    from snapshots import RangeFile

    layout = []
    with h5py.File(RangeFile(url), "r") as f:
        for name in FIELDS:
            if name not in f:
                continue
            data = f[name]
            offset = data.id.get_offset()
            if offset is None:
                raise RuntimeError(f"column is not contiguous, fetch the full file: {name} in {url}")
            layout.append((name, data.dtype, data.shape, offset, data.id.get_storage_size()))
    for name, dtype, shape, offset, size in layout:
        yield name, np.frombuffer(read_range(url, offset, offset + size - 1), dtype).reshape(shape)


def local_columns(path):
    import h5py
    from camels import FIELDS

    with h5py.File(path, "r") as f:
        for name in FIELDS:
            if name in f:
                yield name, f[name][()]


def write_columns(columns, target):
    import h5py

    partial = target.with_suffix(".part")
    with h5py.File(partial, "w") as out:
        for name, values in columns:
            out.create_dataset(name, data=values, track_times=False)
    partial.replace(target)


def fetch(relative):
    """Make one column file if absent, then verify it against the register."""
    guard(relative)
    url, full, target = SERVER + relative, local_path(relative), columns_path(relative)
    name = target.relative_to(ROOT).as_posix()
    with _lock:
        known = read_register().get(name)
    if not target.exists():
        target.parent.mkdir(parents=True, exist_ok=True)
        write_columns(local_columns(full) if full.exists() else remote_columns(url), target)
    checksum, size = digest(target), target.stat().st_size
    if known:
        if (size, checksum) != known[2:]:
            raise RuntimeError(f"input differs from the register: {name}")
        return name, "verified"
    modified = remote_header(url)[1]
    with _lock:
        rows = read_register()
        rows[name] = (url, f"columns of upstream {modified}", size, checksum)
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
