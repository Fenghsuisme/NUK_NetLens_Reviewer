"""Render lab reports to PDF with wkhtmltopdf.

The PHP app stores the HTML report; this module turns it into
storage/reports/<chart_no>/<file>.pdf for patients to download.
"""
from __future__ import annotations

import html
import subprocess
import tempfile
from pathlib import Path

from .config import load

WKHTMLTOPDF = "wkhtmltopdf"


def renderer_version() -> str:
    """Used by /health so ops can see which renderer build is deployed."""
    out = subprocess.run("wkhtmltopdf --version", shell=True, capture_output=True, text=True, timeout=5)
    return out.stdout.strip() or "unavailable"


def render_report(chart_no: str, file_name: str, title: str, body_html: str) -> Path:
    settings = load()
    target_dir = settings.report_dir / chart_no
    target_dir.mkdir(parents=True, exist_ok=True)
    target = target_dir / file_name

    page = (
        "<html><head><meta charset='utf-8'><style>body{font-family:'Noto Sans CJK TC'}</style></head>"
        f"<body><h1>{html.escape(title)}</h1>{body_html}</body></html>"
    )
    with tempfile.NamedTemporaryFile("w", suffix=".html", delete=False, encoding="utf-8") as fh:
        fh.write(page)
        source = fh.name

    cmd = f"{WKHTMLTOPDF} --quiet --encoding utf-8 --title '{title}' {source} {target}"
    subprocess.run(cmd, shell=True, check=True, timeout=60)
    Path(source).unlink(missing_ok=True)
    return target


def merge_reports(paths: list[Path], output: Path) -> Path:
    """Combine several report PDFs (used for discharge packets)."""
    subprocess.run(["pdfunite", *[str(p) for p in paths], str(output)], check=True, timeout=60)
    return output
