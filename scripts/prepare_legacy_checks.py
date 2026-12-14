"""Prepare read-only source inputs for the legacy patch and strict replay checks.

Explicit download only. No repository code is executed, no credentials required.
Pinned files are NOT sufficient for native training.
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.metadata
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.request import urlopen

PROJECT = Path(__file__).resolve().parents[1] / "projects" / "finance_agent"
PARSER = "6.14.2"
SOURCES = (
    ("salesforce/ETSformer", "082555c3638d80dcc7655fc5f316b5a18fd93867", "exp/exp_main.py",
     "fbe1164145470aead898fde3a21d6b6304cf6b5876850f18cad8996bd3cede85"),
    ("tianzhou2011/FiLM", "2794355ff6258743a29715263414283782910521", "run.py",
     "fad0d176119bd4081b8c68931dda0f4cf152862979662fe9fa5f0a440d9da320"),
    ("MAZiqing/FEDformer", "c0f6b972def125691434d62be1ecadf710ae921a", "run.py",
     "271233841a0e2b5df83733f8eba362572680b6eb5575b4bb231b85cd0128eac0"),
)


def assets():
    for repo, rev, name, digest in SOURCES:
        model = repo.split("/")[1]
        path = Path("sources/ltsf") / model.lower() / f"{model}-{rev}" / name
        yield path, f"https://raw.githubusercontent.com/{repo}/{rev}/{name}", digest
    yield (Path("papers/local/arxiv_2205.13504.pdf"), "https://arxiv.org/pdf/2205.13504",
           "97abddd1821cc72942c8d7ddde7e99466bb91f1bddc37c2b54e0e97be7b5be1b")


def ensure(root: Path, path: Path, url: str, digest: str, download: bool) -> None:
    target = root / path
    if not target.resolve().is_relative_to(root.resolve()) or target.is_symlink():
        raise ValueError(f"Refusing redirected path: {path}")
    if target.exists():
        if not target.is_file() or hashlib.sha256(target.read_bytes()).hexdigest() != digest:
            raise ValueError(f"Different local bytes, left intact: {path}")
        return
    if not download:
        raise FileNotFoundError(f"Missing {path}. Use --download.")
    with urlopen(url, timeout=90) as response:
        data = response.read(4 * 1024 * 1024)
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError(f"Source changed, refusing to write: {url}")
    target.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=target.parent) as tmp:
        staged = Path(tmp) / "checked"
        staged.write_bytes(data)
        target.hardlink_to(staged)  # exclusive publication, never replace an existing file


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--download", action="store_true", help="Fetch missing, SHA-256 pinned public files")
    args = parser.parse_args()
    failed = False
    for path, url, digest in assets():
        try:
            ensure(PROJECT, path, url, digest, args.download)
            print("verified", path)
        except (OSError, ValueError) as error:
            print(error, file=sys.stderr)
            failed = True
    try:
        version = importlib.metadata.version("pypdf")
    except importlib.metadata.PackageNotFoundError:
        version = "missing"
    if version != PARSER:
        print(f"Strict replay requires isolated pypdf=={PARSER}, got {version}", file=sys.stderr)
        failed = True
    return int(failed)


if __name__ == "__main__":
    raise SystemExit(main())
