"""Reproduce the experimental engine archive without writing to stable releases."""
import argparse
import gzip
import hashlib
import io
from pathlib import Path
import sys
import tarfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
LIB = ROOT/"lib/decision-principles"
ARCHIVE = "experimental-20261214.tar.gz"
sys.path.insert(0, str(ROOT/"pages"))
from batch_runs import sources


def pack():
    paths = sources() + [LIB/"studies/standards-transfer/Run.lean",
                         LIB/"studies/narrative-pilot/Forward.lean"]
    manifest = []
    data = io.BytesIO()
    with tarfile.open(fileobj=data, mode="w", format=tarfile.USTAR_FORMAT) as tar:
        for path in sorted(paths):
            name = path.relative_to(ROOT).as_posix()
            raw = path.read_bytes()
            manifest.append(hashlib.sha256(raw).hexdigest()+"  "+name+"\n")
            info = tarfile.TarInfo(name)
            info.size = len(raw)
            tar.addfile(info, io.BytesIO(raw))
    dest = io.BytesIO()
    with gzip.GzipFile(fileobj=dest, mode="wb", mtime=0) as gz:
        gz.write(data.getvalue())
    return "".join(manifest).encode(), dest.getvalue()


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--create", action="store_true", help="Initial capture only")
    args = p.parse_args()
    manifest, data = pack()
    sha = hashlib.sha256(data).hexdigest()
    for name, blob in [("sources.sha256", manifest), (ARCHIVE, data),
                       (ARCHIVE+".sha256", f"{sha}  {ARCHIVE}\n".encode())]:
        if args.create:
            with (HERE/name).open("xb") as f:
                f.write(blob)
        if (HERE/name).read_bytes() != blob:
            raise ValueError(f"Source or archive mismatch in {name}")
    print(len(manifest.splitlines()), "engine files", sha)
