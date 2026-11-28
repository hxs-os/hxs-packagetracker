#!/usr/bin/env /usr/bin/python3
import difflib
import hashlib
import sys
import urllib.request
from pathlib import Path
from string import Template


def get_checksum(url: str) -> str:
    h = hashlib.new("sha256")
    with urllib.request.urlopen(url) as r:
        while chunk := r.read(64 * 1024):
            h.update(chunk)
    return h.hexdigest().lower()


def parse_formula(p: Path) -> dict:
    d = {}

    cont = p.read_text()

    for lin in cont.splitlines():
        if lin.startswith(("build()", "prepare()")):
            break

        if not lin or lin.startswith("#"):
            continue

        if "=" not in lin:
            continue

        k, v = lin.split("=", 1)
        d[k] = Template(v.strip("'\" ")).safe_substitute(d)

    return d


def rebuild_formula(p: Path, checksum: str) -> str:
    lines = p.read_text().splitlines(keepends=True)
    new = f"pkgchecksum=sha256:{checksum!s}\n"
    ck_i = None
    src_i = None

    for i, line in enumerate(lines):
        if line.startswith(("build()", "prepare()")):
            break
        if line.startswith("pkgchecksum="):
            ck_i = i
            break
        elif line.startswith("pkgsrc="):
            src_i = i
        else:
            ck_i = i

    if ck_i is not None:
        lines[ck_i] = new
    elif src_i is not None:
        lines.insert(src_i + 1, new)

    return "".join(lines)


def main():
    if len(sys.argv) < 2:
        print(f"usage: {sys.argv[0]!s} formula_path [-d]", file=sys.stderr)
        return 1

    p = Path(sys.argv[1])

    formula = parse_formula(p)
    src = formula.get("pkgsrc", "").strip()

    if not src:
        print("> formula does not have a 'pkgsrc' key, skipping", file=sys.stderr)
        return 0

    print(f"> formula {formula['pkgname']!s}@{formula['pkgver']!s}")
    print(f"> downloading {src!s}")

    checksum = get_checksum(src)
    print(f"> got checksum: '{checksum}'")

    reb = rebuild_formula(p, checksum)
    if len(sys.argv) == 3 and sys.argv[2].strip().lower() == "-d":
        print("dry run: would write")
        for line in reb.splitlines():
            print(f"dry run: {line!s}")
    else:
        print(f"> writing {reb}")
        p.write_text(reb)
    return 0


if __name__ == "__main__":
    sys.exit(main())
