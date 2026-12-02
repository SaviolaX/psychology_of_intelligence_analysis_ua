#!/usr/bin/env python3
"""Check EPUB ZIP integrity, XML files, navigation targets, and resources."""

from __future__ import annotations

import argparse
import posixpath
import zipfile
from pathlib import Path
from xml.etree import ElementTree


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("epub", type=Path)
    args = parser.parse_args()

    with zipfile.ZipFile(args.epub) as archive:
        bad = archive.testzip()
        if bad:
            raise SystemExit(f"Corrupt ZIP member: {bad}")

        names = set(archive.namelist())
        if archive.read("mimetype") != b"application/epub+zip":
            raise SystemExit("Invalid EPUB mimetype")

        xml_names = [
            name
            for name in names
            if name.endswith((".xml", ".opf", ".ncx", ".xhtml"))
        ]
        roots = {
            name: ElementTree.fromstring(archive.read(name)) for name in xml_names
        }

        ids = {
            name: {
                element.attrib["id"]
                for element in root.iter()
                if "id" in element.attrib
            }
            for name, root in roots.items()
        }
        missing: list[str] = []
        for name, root in roots.items():
            base = posixpath.dirname(name)
            for element in root.iter():
                for attribute in ("href", "src"):
                    target = element.attrib.get(attribute)
                    if not target or "://" in target:
                        continue
                    path, separator, fragment = target.partition("#")
                    resolved = (
                        name
                        if not path
                        else posixpath.normpath(posixpath.join(base, path))
                    )
                    if resolved not in names:
                        missing.append(f"{name}: {target} -> {resolved}")
                    elif separator and fragment and fragment not in ids.get(resolved, set()):
                        missing.append(
                            f"{name}: missing fragment #{fragment} in {resolved}"
                        )

        if missing:
            raise SystemExit("Missing EPUB targets:\n" + "\n".join(missing))

        xhtml = [name for name in names if name.endswith(".xhtml")]
        images = [
            name
            for name in names
            if name.lower().endswith((".png", ".jpg", ".jpeg", ".gif", ".svg"))
        ]
        print(
            f"PASS {args.epub}: {len(names)} members, "
            f"{len(xhtml)} XHTML files, {len(images)} images"
        )


if __name__ == "__main__":
    main()
