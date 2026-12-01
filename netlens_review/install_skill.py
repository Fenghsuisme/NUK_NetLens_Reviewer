"""安裝 netlens-review skill 到 Claude Code。

    python -m netlens_review.install_skill                 # 全域：~/.claude/skills/netlens-review
    python -m netlens_review.install_skill --dest <專案>    # 只裝在某個專案：<專案>/.claude/skills/netlens-review
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REVIEWER = HERE.parent


def install(dest_root: Path | None = None) -> Path:
    base = (dest_root / ".claude" / "skills") if dest_root else Path.home() / ".claude" / "skills"
    target = base / "netlens-review"
    target.mkdir(parents=True, exist_ok=True)
    text = (HERE / "skill" / "netlens-review" / "SKILL.md").read_text(encoding="utf-8")
    python = str(Path(sys.executable).resolve()).replace("\\", "/")
    text = text.replace("{{PYTHON}}", python).replace("{{REVIEWER}}", str(REVIEWER).replace("\\", "/"))
    (target / "SKILL.md").write_text(text, encoding="utf-8")
    return target


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--dest", help="專案資料夾（不指定時裝到全域）")
    a = ap.parse_args()
    print(f"已安裝：{install(Path(a.dest).resolve() if a.dest else None)}")
