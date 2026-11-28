"""Static checks for the published Meeting Lab site (run in CI and before publishing).

Verifies that every file the site needs is present and that nothing that should not be published
slipped in. Standard library only; run from the repository root:  python .github/scripts/check_site.py
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ALLOWED = {".html", ".js", ".css", ".json", ".mp3", ".svg", ".woff", ".woff2", ".png", ".ico", ".md", ".txt", ".yml", ".py"}
NOT_SERVED = {".git", ".github"}
FORBIDDEN_PATTERNS = [r"[A-Z]:\\\\", r"[A-Z]:/(Users|OneDrive)", r"meeting-lab-env", r"BEGIN (RSA|OPENSSH) PRIVATE KEY",
                      r"ghp_[A-Za-z0-9]{20,}", r"sk-ant-[A-Za-z0-9-]{10,}"]
MAX_FILE_MB = 50

errors = []


def err(msg):
    errors.append(msg)


def main():
    if not (ROOT / "index.html").exists():
        err("index.html missing")
    # 1. files referenced by index.html exist
    html = (ROOT / "index.html").read_text(encoding="utf-8") if (ROOT / "index.html").exists() else ""
    for ref in re.findall(r'(?:src|href)="([^"#?]+)"', html):
        if ref.startswith(("http:", "https:", "//")):
            err(f"index.html references an external URL: {ref}")
        elif not (ROOT / ref.lstrip("./")).exists():
            err(f"index.html references missing file: {ref}")
    # 2. replay data and recordings referenced by the catalog exist
    cat_p = ROOT / "data" / "catalog.json"
    n_exp = n_audio = 0
    previews = set()
    if not cat_p.exists():
        err("data/catalog.json missing")
    else:
        cat = json.loads(cat_p.read_text(encoding="utf-8"))
        for d in cat["demos"]:
            if not d.get("available"):
                err(f"demo {d['id']} has no experiments")
            for e in d.get("available", []):
                p = ROOT / "data" / "experiments" / f"{e['id']}.json"
                if not p.exists():
                    err(f"missing experiment data {p.relative_to(ROOT)}")
                    continue
                b = json.loads(p.read_text(encoding="utf-8"))
                n_exp += 1
                for r in b["rooms"]:
                    a = ROOT / r["audio"]
                    if not a.exists() or a.stat().st_size < 10_000:
                        err(f"missing or empty recording {r['audio']}")
                    n_audio += 1
                for pid, part in b.get("participants", {}).items():
                    v = part.get("voice_preview")
                    if v:
                        if not (ROOT / v).exists():
                            err(f"missing voice preview {v} ({e['id']}/{pid})")
                        else:
                            previews.add(v)
    # 3. nothing unexpected, oversized or sensitive
    for f in ROOT.rglob("*"):
        rel = f.relative_to(ROOT)
        if not f.is_file() or rel.parts[0] in NOT_SERVED:
            continue
        if f.suffix.lower() not in ALLOWED and f.name not in (".nojekyll", ".gitignore"):
            err(f"unexpected file type: {rel}")
        if f.stat().st_size > MAX_FILE_MB * 1e6:
            err(f"file too large: {rel}")
        if f.suffix.lower() in (".html", ".js", ".css", ".json", ".md", ".txt"):
            text = f.read_text(encoding="utf-8", errors="ignore")
            for pat in FORBIDDEN_PATTERNS:
                if re.search(pat, text):
                    err(f"forbidden pattern {pat!r} in {rel}")
    print(f"checked: {n_exp} experiments, {n_audio} recordings, {len(previews)} voice previews")
    if errors:
        print("\n".join("ERROR: " + e for e in errors))
        sys.exit(1)
    print("site OK")


if __name__ == "__main__":
    main()
