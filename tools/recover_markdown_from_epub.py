#!/usr/bin/env python3
"""Recover clean chapter Markdown from the finished Ukrainian EPUB files."""

from __future__ import annotations

import re
import shutil
import subprocess
import tempfile
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
OUTPUT = ROOT / "markdown_uk"
MEDIA = OUTPUT / "media"
PANDOC = Path("/home/saviola/.local/bin/pandoc")


def convert_epub(chapter: int, image_name: str | None = None) -> None:
    epub = ROOT / f"chapter{chapter:02d}_uk.epub"
    with tempfile.TemporaryDirectory() as temporary:
        raw = Path(temporary) / "raw.md"
        media_root = Path(temporary) / "media"
        subprocess.run(
            [
                str(PANDOC),
                str(epub),
                "-t",
                "gfm",
                "--wrap=none",
                f"--extract-media={media_root}",
                "-o",
                str(raw),
            ],
            check=True,
        )
        text = raw.read_text(encoding="utf-8")

        # Discard EPUB title-page/navigation material and retain the chapter.
        text = text[text.index("# ") :]

        # Pandoc preserves EPUB section containers as raw HTML in GFM.
        text = re.sub(r"^<div\b[^>]*>\s*$\n?", "", text, flags=re.MULTILINE)
        text = re.sub(r"^</div>\s*$\n?", "", text, flags=re.MULTILINE)
        text = re.sub(r"^-{20,}\s*$", "---", text, flags=re.MULTILINE)

        # The EPUB backlink is rendered as the note number plus punctuation.
        # Pandoc already supplies the Markdown note label, so remove that dot.
        text = re.sub(r"^(\[\^\d+\]:) \. ", r"\1 ", text, flags=re.MULTILINE)

        if image_name:
            figure = re.compile(
                r"<figure>\s*"
                r'<img src="[^"]+" alt="([^"]+)" />\s*'
                r"<figcaption[^>]*>.*?</figcaption>\s*"
                r"</figure>",
                flags=re.DOTALL,
            )
            text, replacements = figure.subn(
                rf"![\1](media/{image_name})", text
            )
            if replacements != 1:
                raise RuntimeError(
                    f"Expected one figure in chapter {chapter}, found {replacements}"
                )

            with zipfile.ZipFile(epub) as archive:
                images = [
                    name
                    for name in archive.namelist()
                    if name.lower().endswith((".gif", ".png", ".jpg", ".jpeg"))
                ]
                if len(images) != 1:
                    raise RuntimeError(
                        f"Expected one EPUB image in chapter {chapter}, "
                        f"found {len(images)}"
                    )
                (MEDIA / image_name).write_bytes(archive.read(images[0]))

        text = re.sub(r"\n{3,}", "\n\n", text).strip() + "\n"
        (OUTPUT / f"ch{chapter:02d}.md").write_text(text, encoding="utf-8")


def copy_existing_chapter() -> None:
    text = (ROOT / "uk" / "ch05.md").read_text(encoding="utf-8")
    text = text.replace("../media/figure05.png", "media/figure05.png")
    (OUTPUT / "ch05.md").write_text(text, encoding="utf-8")
    shutil.copyfile(ROOT / "media" / "figure05.png", MEDIA / "figure05.png")


def main() -> None:
    MEDIA.mkdir(parents=True, exist_ok=True)
    convert_epub(3)
    convert_epub(4, "figure04.gif")
    copy_existing_chapter()
    print(f"Recovered Ukrainian Markdown chapters to {OUTPUT}")


if __name__ == "__main__":
    main()
