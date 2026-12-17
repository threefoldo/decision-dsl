"""Byte checks of canonical JSON lines. The compressed container is not used as a hash of the trace."""
import gzip
from pathlib import Path
from inputs import HERE, check
from experiment import compact


def capture(path, content, create=False):
    data = content.encode("utf-8")
    if create:
        with path.open("xb") as f:
            if path.suffix == ".gz":
                with gzip.GzipFile(filename="", mode="wb", fileobj=f, mtime=0) as z:
                    z.write(data)
            else:
                f.write(data)
    stored = path.read_bytes()
    check((gzip.decompress(stored) if path.suffix == ".gz" else stored) == data, path.name + " changed")


def lines(rows):
    return "".join(compact(r) + "\n" for r in rows)


def table(header, body):
    rows = [header] + list(body)
    check(all(len(r) == len(header) for r in rows), "column count")
    check(all(not any(ch in str(f) for ch in "|\n\r") for r in rows for f in r), "invalid cell")
    return "".join("|".join(str(f) for f in row) + "\n" for row in rows)


def record(name, content, create=False, directory=HERE):
    capture(Path(directory) / name, content, create)
