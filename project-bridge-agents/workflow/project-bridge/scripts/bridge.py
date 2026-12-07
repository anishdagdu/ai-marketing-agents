#!/usr/bin/env python3
"""Project Bridge helper: inventory a source folder and copy its documents into a target project.

Standard library only (Python 3.8+). Read-only on the source: it never edits, moves or deletes
anything there. In the target it only adds or updates files under imported/<name>/ and never
deletes. Secrets and build junk are skipped.

  python3 bridge.py scan SOURCE [--preview 1500] [--out inventory.json]
  python3 bridge.py copy SOURCE TARGET [--name NAME] [--dry-run]

scan  prints a JSON inventory (path, size, modified, sha256, kind, text preview) for the agent
      to summarise. Office files (.docx/.pptx/.xlsx) get their text pulled from the XML inside.
copy  copies new or changed files to TARGET/imported/NAME/, keeping folder structure, and records
      hashes in TARGET/imported/NAME/.bridge-manifest.json so the next run only copies changes.
      A target file that was edited after the last copy is left alone and reported as a conflict.
"""
import argparse
import fnmatch
import hashlib
import json
import os
import re
import shutil
import sys
import zipfile
from datetime import datetime, timezone

SKIP_DIRS = {".git", "node_modules", ".venv", "venv", "__pycache__", ".next", "dist", "build",
             ".cache", ".idea", ".vscode", ".pytest_cache", ".mypy_cache", "imported"}
SKIP_FILES = {".DS_Store", "Thumbs.db"}
SECRET_PATTERNS = [".env", ".env.*", "*.pem", "*.key", "*.p12", "*.pfx", "id_rsa*", "id_ed25519*",
                   "*credentials*.json", "*secret*", "*token*.json", ".npmrc", ".netrc", ".pypirc",
                   "settings.local.json", "*.keystore", "service-account*.json"]
TEXT_EXT = {".md", ".txt", ".csv", ".tsv", ".json", ".yaml", ".yml", ".html", ".htm", ".xml",
            ".py", ".js", ".ts", ".tsx", ".jsx", ".sh", ".sql", ".css", ".toml", ".ini", ".rst"}
OFFICE_EXT = {".docx", ".pptx", ".xlsx"}
READ_TOOL_EXT = {".pdf", ".png", ".jpg", ".jpeg", ".gif", ".webp", ".ipynb"}
MANIFEST = ".bridge-manifest.json"


def is_secret(name):
    return any(fnmatch.fnmatch(name.lower(), p) for p in SECRET_PATTERNS)


def walk(src):
    for root, dirs, files in os.walk(src):
        dirs[:] = sorted(d for d in dirs if d not in SKIP_DIRS and not d.startswith(".") or d == ".claude")
        for f in sorted(files):
            full = os.path.join(root, f)
            rel = os.path.relpath(full, src)
            if f in SKIP_FILES or os.path.islink(full):
                continue
            yield rel, full, is_secret(f)


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def office_text(path, ext):
    try:
        with zipfile.ZipFile(path) as z:
            if ext == ".docx":
                names = ["word/document.xml"]
            elif ext == ".pptx":
                names = sorted((n for n in z.namelist() if re.match(r"ppt/slides/slide\d+\.xml$", n)),
                               key=lambda n: int(re.findall(r"\d+", n)[-1]))
            else:
                names = ["xl/sharedStrings.xml"] if "xl/sharedStrings.xml" in z.namelist() else []
            parts = []
            for n in names:
                xml = z.read(n).decode("utf-8", "ignore")
                xml = re.sub(r"</(w:p|a:p|si)>", "\n", xml)
                parts.append(re.sub(r"<[^>]+>", "", xml))
            return re.sub(r"\n\s*\n+", "\n", "\n".join(parts)).strip()
    except (zipfile.BadZipFile, KeyError, OSError):
        return ""


def preview(path, ext, n):
    if ext in OFFICE_EXT:
        return office_text(path, ext)[:n]
    if ext in TEXT_EXT:
        with open(path, "r", encoding="utf-8", errors="ignore") as fh:
            text = fh.read(n * 4)
        if ext in {".html", ".htm"}:
            text = re.sub(r"(?is)<(script|style)[^>]*>.*?</\1>", " ", text)
            text = re.sub(r"<[^>]+>", " ", text)
        return re.sub(r"\s+", " ", text).strip()[:n]
    return ""


def kind(ext):
    if ext in TEXT_EXT:
        return "text"
    if ext in OFFICE_EXT:
        return "office"
    if ext in READ_TOOL_EXT:
        return "read-with-Read-tool"
    if ext == ".zip":
        return "archive (not opened)"
    return "binary (not read)"


def cmd_scan(a):
    src = os.path.abspath(a.source)
    items, skipped = [], []
    for rel, full, secret in walk(src):
        if secret:
            skipped.append({"path": rel, "reason": "looks like a secret or credential file"})
            continue
        ext = os.path.splitext(rel)[1].lower()
        st = os.stat(full)
        items.append({
            "path": rel, "size": st.st_size,
            "modified": datetime.fromtimestamp(st.st_mtime, timezone.utc).strftime("%Y-%m-%d"),
            "sha256": sha256(full), "kind": kind(ext),
            "preview": preview(full, ext, a.preview) if st.st_size < 50_000_000 else "",
        })
    out = {"source": src, "scanned": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
           "files": len(items), "skipped": skipped, "items": items}
    text = json.dumps(out, indent=1, ensure_ascii=False)
    if a.out:
        with open(a.out, "w", encoding="utf-8") as fh:
            fh.write(text)
        print(f"Wrote {len(items)} items ({len(skipped)} skipped) to {a.out}")
    else:
        print(text)


def cmd_copy(a):
    src = os.path.abspath(a.source)
    tgt = os.path.abspath(a.target)
    if tgt == src or tgt.startswith(src + os.sep):
        sys.exit("Target must not be inside the source folder.")
    name = a.name or os.path.basename(src.rstrip(os.sep))
    dest_root = os.path.join(tgt, "imported", name)
    man_path = os.path.join(dest_root, MANIFEST)
    manifest = {}
    if os.path.exists(man_path):
        with open(man_path, encoding="utf-8") as fh:
            manifest = json.load(fh).get("files", {})
    report = {"new": [], "updated": [], "unchanged": [], "conflict": [], "skipped_secret": [],
              "removed_at_source": []}
    seen = set()
    for rel, full, secret in walk(src):
        if secret:
            report["skipped_secret"].append(rel)
            continue
        seen.add(rel)
        h = sha256(full)
        dest = os.path.join(dest_root, rel)
        prev = manifest.get(rel)
        if os.path.exists(dest):
            dh = sha256(dest)
            if prev and dh != prev:
                report["conflict"].append(rel)  # edited in the target since the last copy
                continue
            if dh == h:
                report["unchanged"].append(rel)
                manifest[rel] = h
                continue
            bucket = "updated"
        else:
            bucket = "new"
        report[bucket].append(rel)
        if not a.dry_run:
            os.makedirs(os.path.dirname(dest), exist_ok=True)
            shutil.copy2(full, dest)
            manifest[rel] = h
    report["removed_at_source"] = sorted(set(manifest) - seen)  # kept in target, never deleted
    if not a.dry_run:
        os.makedirs(dest_root, exist_ok=True)
        with open(man_path, "w", encoding="utf-8") as fh:
            json.dump({"source": src, "copied": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
                       "files": manifest}, fh, indent=1)
    summary = {k: len(v) for k, v in report.items()}
    print(json.dumps({"dest": dest_root, "dry_run": a.dry_run, "counts": summary,
                      "new": report["new"], "updated": report["updated"],
                      "conflict": report["conflict"], "skipped_secret": report["skipped_secret"],
                      "removed_at_source": report["removed_at_source"]}, indent=1))


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("scan")
    s.add_argument("source")
    s.add_argument("--preview", type=int, default=1500)
    s.add_argument("--out")
    c = sub.add_parser("copy")
    c.add_argument("source")
    c.add_argument("target")
    c.add_argument("--name")
    c.add_argument("--dry-run", action="store_true")
    a = p.parse_args()
    cmd_scan(a) if a.cmd == "scan" else cmd_copy(a)


if __name__ == "__main__":
    main()
