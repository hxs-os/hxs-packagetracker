#!/usr/bin/env python3
import sys
from pathlib import Path
from string import Template

BASE_FORMULA = """#!/bin/sh

#ebs.formulae
ebsver=1

pkgname=$NAME
pkgver=$VERSION
pkgsrc=
pkgchecksum=
pkgdesc=""
pkgmaintainer=""
pkglicense=""
pkghomepage=""
pkgdeps="musl"
pkgmakedeps="meson,ninja"
# pkgtriggers="man"
# pkgprovides="lib$LIBNAME"

prepare() {
    patch -Np0 <"$filesdir/0001-example.patch"
}

build() {
    ./configure ${CONFIGUREFLAGS:-} \\
        --prefix=/usr --sysconfdir=/etc --localstatedir=/var \\
        --disable-rpath --enable-year2038
    make
}

check() {
    make check
}

package() {
    make install-strip DESTDIR="$pkgdir"
}

"""

BASE_MESON_FORMULA = """#!/bin/sh

#ebs.formulae
ebsver=1

pkgname=$NAME
pkgver=$VERSION
pkgsrc=
pkgchecksum=
pkgdesc=""
pkgmaintainer=""
pkglicense=""
pkghomepage=""
pkgdeps="musl"
pkgmakedeps="meson,ninja"
# pkgtriggers="man"
# pkgprovides="lib$LIBNAME"

prepare() {
    patch -Np0 <"$filesdir/0001-example.patch"
}

build() {
    meson setup build ${MESONFLAGS:-} \\
        --prefix=/usr --sysconfdir=/etc --localstatedir=/var \\
        --libdir=lib --buildtype=release
    meson compile -C build
}

check() {
    meson test -C build
}

package() {
    meson install -C build --strip --destdir "$pkgdir"
}

"""


if __name__ == "__main__":
    if len(sys.argv) < 3:
        print(f"usage: {sys.argv[0]!s} name version [-m]", file=sys.stderr)
        sys.exit(1)

    name = sys.argv[1]
    version = sys.argv[2]

    path = Path(f"{name!s}/{name!s}-{version!s}.ebs")
    if path.exists():
        print(f"! '{path!s}' already exists", file=sys.stderr)
        sys.exit(1)

    path.parent.mkdir(parents=True, exist_ok=True)

    print(f"> creating {name!s}/{name!s}-{version!s}.ebs")

    if len(sys.argv) == 4 and sys.argv[3].strip().lower() == "-m":
        base = BASE_MESON_FORMULA
    else:
        base = BASE_FORMULA
    formula = Template(base).safe_substitute(
        {
            "NAME": name,
            "VERSION": version,
            "LIBNAME": name if not name.startswith("lib") else name.removeprefix("lib"),
        }
    )

    path.write_text(formula)

    print("> done")
