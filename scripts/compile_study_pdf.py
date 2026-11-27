"""Compile self-contained TeX into PDF using an ASCII build name.

Some Windows TeX installations cannot create log files whose names contain
Chinese characters. Build as study.tex in a temporary directory while keeping
the delivered TeX and PDF names descriptive, and bundle any local images
referenced by \\includegraphics into ASCII asset names inside the build dir.
"""

from __future__ import annotations

import argparse
import re
import shutil
import subprocess
import tempfile
from pathlib import Path


INCLUDEGRAPHICS = re.compile(
    r"\\includegraphics(\[[^\]]*\])?\{(?:\\detokenize\{([^{}]+)\}|([^{}]+))\}"
)


def prepare_tex_and_assets(source: Path, build: Path) -> Path:
    """Copy source TeX and any referenced local images into the ASCII build dir."""
    text = source.read_text(encoding="utf-8")
    copied: dict[Path, str] = {}

    def replace_image(match: re.Match[str]) -> str:
        opts = match.group(1) or ""
        raw_path = (match.group(2) or match.group(3) or "").strip()
        candidate = Path(raw_path)
        if not candidate.is_absolute():
            candidate = (source.parent / candidate).resolve()
        if not candidate.is_file():
            return match.group(0)
        if candidate not in copied:
            suffix = candidate.suffix.lower() or ".png"
            asset_name = f"asset_{len(copied) + 1:03d}{suffix}"
            shutil.copyfile(candidate, build / asset_name)
            copied[candidate] = asset_name
        return rf"\includegraphics{opts}{{{copied[candidate]}}}"

    rewritten = INCLUDEGRAPHICS.sub(replace_image, text)
    tex = build / "study.tex"
    tex.write_text(rewritten, encoding="utf-8")
    return tex


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("source", type=Path, help="Self-contained TeX source")
    parser.add_argument("output", type=Path, help="Final PDF file")
    parser.add_argument("--compiler", choices=["xelatex", "lualatex"], default="xelatex")
    args = parser.parse_args()
    compiler = shutil.which(args.compiler)
    if compiler is None:
        raise SystemExit(f"{args.compiler} is unavailable; PDF was not created")
    if args.source.suffix.lower() != ".tex" or args.output.suffix.lower() != ".pdf":
        raise SystemExit("Expected a .tex source and .pdf output")

    with tempfile.TemporaryDirectory(prefix="good-learning-") as directory:
        build = Path(directory)
        tex = prepare_tex_and_assets(args.source, build)
        command = [compiler, "-interaction=nonstopmode", "-halt-on-error", tex.name]
        for pass_number in (1, 2):
            result = subprocess.run(
                command, cwd=build, stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT, text=True, encoding="utf-8",
                errors="replace", check=False,
            )
            if result.returncode:
                raise SystemExit(
                    f"{args.compiler} pass {pass_number} failed:\n"
                    + "\n".join(result.stdout.splitlines()[-30:])
                )
        pdf = build / "study.pdf"
        if not pdf.is_file() or pdf.stat().st_size == 0:
            raise SystemExit("Compiler finished without producing a PDF")
        args.output.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(pdf, args.output)
        print(f"Compiled {args.output} with {args.compiler} (2 passes)")


if __name__ == "__main__":
    main()
