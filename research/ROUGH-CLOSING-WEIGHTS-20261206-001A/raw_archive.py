"""Pack or verify the exact chronological runner output in publishable, deterministic gzip parts."""

import argparse
import gzip
import hashlib
import json
from pathlib import Path


TICKET = "ROUGH-CLOSING-WEIGHTS-20261206-001A"
ROOT = Path(__file__).resolve().parents[2]
OUTPUT = ROOT / "artifacts" / TICKET / (TICKET + "-E001_closing_weights")
RAW = OUTPUT / "run" / "results.jsonl"
ARCHIVE = OUTPUT / "full_measurements"
INDEX = ARCHIVE / "index.json"
SIZE = 24 * 1024**2


def write_part(lines, number):
    name = f"part_{number:02}.jsonl.gz"
    path = ARCHIVE / name
    raw = b"".join(lines)
    with path.open("wb") as target:
        with gzip.GzipFile(filename="", mode="wb", mtime=0, fileobj=target) as compressed:
            compressed.write(raw)
    return {"file": name, "records": len(lines), "raw_bytes": len(raw),
            "gzip_bytes": path.stat().st_size, "raw_sha256": hashlib.sha256(raw).hexdigest(),
            "gzip_sha256": hashlib.sha256(path.read_bytes()).hexdigest()}


def pack():
    ARCHIVE.mkdir(exist_ok=True)
    parts, lines, size = [], [], 0
    full = hashlib.sha256()
    with RAW.open("rb") as source:
        for line in source:
            if lines and size + len(line) > SIZE:
                parts.append(write_part(lines, len(parts)))
                lines, size = [], 0
            lines.append(line)
            size += len(line)
            full.update(line)
    if lines:
        parts.append(write_part(lines, len(parts)))
    entry = {"payload": "run/results.jsonl", "ordering": "concatenate decompressed parts in array order",
             "raw_sha256": full.hexdigest(), "records": sum(i["records"] for i in parts),
             "raw_bytes": RAW.stat().st_size, "parts": parts}
    INDEX.write_text(json.dumps(entry, indent=2) + "\n")


def verify(restore):
    index = json.loads(INDEX.read_text())
    full = hashlib.sha256()
    byte_count = record_count = 0
    for part in index["parts"]:
        compressed = (ARCHIVE / part["file"]).read_bytes()
        assert hashlib.sha256(compressed).hexdigest() == part["gzip_sha256"]
        raw = gzip.decompress(compressed)
        assert hashlib.sha256(raw).hexdigest() == part["raw_sha256"]
        assert raw.count(b"\n") == part["records"] and len(raw) == part["raw_bytes"]
        record_count += part["records"]
        byte_count += len(raw)
        full.update(raw)
    assert record_count == index["records"] == 304 and byte_count == index["raw_bytes"]
    assert full.hexdigest() == index["raw_sha256"]
    if RAW.exists():
        with RAW.open("rb") as source:
            assert hashlib.file_digest(source, "sha256").hexdigest() == full.hexdigest()
    elif restore:
        RAW.parent.mkdir(exist_ok=True)
        temporary = RAW.with_suffix(".restoring")
        with temporary.open("xb") as target:
            for part in index["parts"]:
                target.write(gzip.decompress((ARCHIVE / part["file"]).read_bytes()))
        temporary.replace(RAW)
    print(f"{record_count} records, {byte_count} exact bytes, SHA-256 {full.hexdigest()}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("pack", "verify", "restore"))
    action = parser.parse_args().action
    if action == "pack":
        pack()
    verify(restore=action == "restore")
