"""Bounded, inert source snapshots. No participant code is imported or executed."""

import hashlib
import io
import os
import re
import shutil
import stat
import uuid
import zipfile
from pathlib import Path, PurePosixPath

from .network import github_archive

MAX_FILES = 20_000
MAX_TOTAL = 100_000_000
MAX_FILE = 500_000
EXCLUDED_DIRS = {".git", ".venv", "venv", "node_modules", "__pycache__", ".next", "dist", "build", ".kairos", ".idea", ".pytest_cache"}
EXCLUDED_NAMES = {"package-lock.json", "yarn.lock", "pnpm-lock.yaml", "poetry.lock", "uv.lock", ".DS_Store"}
TEXT_EXT = {".py", ".js", ".jsx", ".ts", ".tsx", ".json", ".md", ".txt", ".yaml", ".yml", ".toml", ".ini", ".cfg", ".html", ".css", ".scss", ".sql", ".sh", ".ps1", ".bat", ".go", ".rs", ".java", ".c", ".cpp", ".h", ".hpp", ".ino", ".cs", ".swift", ".kt", ".dart", ".vue", ".svelte", ".xml", ".graphql", ".proto", ".r", ".ipynb"}


def redact(text):
    text = re.sub(r"\b(?:sk-[A-Za-z0-9_-]{12,}|gh[pousr]_[A-Za-z0-9_]{12,}|github_pat_[A-Za-z0-9_]{12,}|AKIA[A-Z0-9]{16})\b", "[REDACTED_TOKEN]", text)
    text = re.sub(r"(?im)((?:api[_-]?key|secret|password|access[_-]?token|auth[_-]?token)\s*[=:]\s*)['\"]([^'\"\r\n]{6,})['\"]", r'\1"[REDACTED]"', text)
    # Preserve line numbers when hiding private keys.
    text = re.sub(r"-----BEGIN [^-]*PRIVATE KEY-----[\s\S]*?-----END [^-]*PRIVATE KEY-----",
                  lambda m: "[REDACTED_PRIVATE_KEY]" + "\n" * m[0].count("\n"), text)
    return text


def exclusion(path):
    name = path.name.lower()
    if any(p.casefold() in EXCLUDED_DIRS for p in path.parts):
        return "dependency, generated or tool directory"
    if name.startswith(".env") and name not in {".env.example", ".env.sample", ".env.template"}:
        return "potential secret file"
    if name in EXCLUDED_NAMES:
        return "lockfile or system metadata"
    if path.suffix.lower() in {".pem", ".key", ".p12", ".pfx", ".sqlite", ".db"} or name in {"credentials", "id_rsa", "id_ed25519"}:
        return "potential credentials or private data"
    if path.suffix.lower() not in TEXT_EXT and name not in {"dockerfile", "makefile", ".gitignore", "license", "procfile", "readme", "notice", "authors"}:
        return "binary or unsupported file format"
    return None


def _write_file(target, relative, raw, manifest):
    reason = exclusion(PurePosixPath(relative))
    item = {"path": relative, "bytes": len(raw), "status": "excluded" if reason else "snapshotted", "reason": reason or "", "sha256": hashlib.sha256(raw).hexdigest()}
    if not reason:
        if len(raw) > MAX_FILE:
            item.update(status="unread", reason="file exceeds 500 KB text limit")
        elif b"\0" in raw:
            item.update(status="unsupported", reason="binary content")
        else:
            try:
                text = redact(raw.decode("utf-8-sig"))
            except UnicodeDecodeError:
                item.update(status="unsupported", reason="not UTF-8 text")
            else:
                out = target / relative
                out.parent.mkdir(parents=True, exist_ok=True)
                out.write_text(text, encoding="utf-8")
                item["lines"] = len(text.splitlines())
    manifest.append(item)


def _local_snapshot(source, target):
    root = Path(source).resolve(strict=True)
    if not root.is_dir():
        raise ValueError("Choose a source repository folder.")
    if target.resolve().is_relative_to(root):
        raise ValueError("The source folder cannot contain the evaluator's data directory.")
    manifest, total = [], 0
    def fail_unreadable(error):
        raise ValueError("A source directory could not be read. No partial snapshot was accepted.") from error
    for current, dirs, files in os.walk(root, followlinks=False, onerror=fail_unreadable):
        here = Path(current)
        dirs.sort()
        for name in list(dirs):
            path = here / name
            if name.casefold() in EXCLUDED_DIRS or path.is_symlink() or getattr(path, "is_junction", lambda: False)():
                if len(manifest) >= MAX_FILES:
                    raise ValueError("Source exceeds the 20,000-entry inventory limit.")
                manifest.append({"path": path.relative_to(root).as_posix() + "/", "bytes": 0, "status": "excluded", "reason": "directory pruned; contents not enumerated"})
                dirs.remove(name)
        for name in sorted(files):
            path = here / name
            relative = path.relative_to(root).as_posix()
            if len(manifest) >= MAX_FILES:
                raise ValueError("Source exceeds the 20,000-entry inventory limit.")
            if path.is_symlink() or getattr(path, "is_junction", lambda: False)():
                manifest.append({"path": relative, "bytes": 0, "status": "excluded", "reason": "symbolic link or junction"})
                continue
            size = path.stat().st_size
            reason = exclusion(PurePosixPath(relative))
            if reason or size > MAX_FILE:
                manifest.append({"path": relative, "bytes": size, "status": "excluded" if reason else "unread", "reason": reason or "file exceeds 500 KB text limit"})
                continue
            raw = path.read_bytes()
            total += len(raw)
            if total > MAX_TOTAL:
                raise ValueError("Source exceeds the 100 MB content limit.")
            _write_file(target, relative, raw, manifest)
    return manifest


def _archive_snapshot(raw, target):
    manifest, total, seen = [], 0, set()
    with zipfile.ZipFile(io.BytesIO(raw)) as archive:
        entries = archive.infolist()
        if len(entries) > MAX_FILES:
            raise ValueError("Archive exceeds the 20,000-entry limit.")
        for entry in entries:
            p = PurePosixPath(entry.filename)
            original = entry.orig_filename
            if p.is_absolute() or ".." in p.parts or "\\" in original or ":" in original or "\x00" in original:
                raise ValueError("Unsafe archive path rejected.")
            if entry.is_dir():
                continue
            if len(p.parts) < 2:
                raise ValueError("Unexpected GitHub archive layout.")
            relative = PurePosixPath(*p.parts[1:]).as_posix()
            # Windows names are case-insensitive and cannot safely represent these paths.
            if any(part.endswith((".", " ")) or part.split(".")[0].upper() in {"CON", "PRN", "AUX", "NUL", *[f"COM{i}" for i in range(1, 10)], *[f"LPT{i}" for i in range(1, 10)]} for part in p.parts):
                raise ValueError("Archive contains unsupported Windows paths.")
            if relative.casefold() in seen:
                raise ValueError("Archive contains colliding paths.")
            seen.add(relative.casefold())
            total += entry.file_size
            if total > MAX_TOTAL:
                raise ValueError("Archive exceeds the 100 MB expanded-content limit.")
            mode = entry.external_attr >> 16
            reason = exclusion(PurePosixPath(relative))
            if stat.S_ISLNK(mode):
                reason = "symbolic link"
            if reason or entry.file_size > MAX_FILE:
                manifest.append({"path": relative, "bytes": entry.file_size, "status": "excluded" if reason else "unread", "reason": reason or "file exceeds 500 KB text limit"})
                continue
            _write_file(target, relative, archive.read(entry), manifest)
    return manifest


def create_snapshot(source, ref, data_dir):
    target = Path(data_dir) / "snapshots" / uuid.uuid4().hex
    target.mkdir(parents=True)
    try:
        if source.startswith("https://"):
            commit, raw = github_archive(source, ref)
            manifest = _archive_snapshot(raw, target)
            origin = "GitHub commit archive"
        else:
            manifest = _local_snapshot(source, target)
            # Local trees may contain uncommitted changes. Never label them as Git commits.
            commit = "tree:" + hashlib.sha256(repr(sorted((m["path"], m.get("sha256", ""), m["status"]) for m in manifest)).encode()).hexdigest()
            origin = "Local working-tree snapshot; not proof of commit or event-time provenance"
        if not any(m["status"] == "snapshotted" for m in manifest):
            raise ValueError("No supported text files were found in this submission.")
        return {"root": str(target), "commit": commit, "origin": origin, "manifest": manifest}
    except Exception:
        shutil.rmtree(target)
        raise

