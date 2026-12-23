"""Build the ready-to-unzip kit: python ai-dlc/tools/make_kit.py <output.zip>

The kit has agent instruction files at its root plus ai-dlc/ without tests or the evaluator's guide.
"""
from __future__ import annotations

import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

SOURCE = Path(__file__).resolve().parent.parent
FILES = [".gitignore", "DLC.md", "INSPECT.md", "PROMPTS.md", "README.md", "START_HERE.md", "dlc", "dlc.cmd", "tools/dlc.py"]
HIDE_ROWS = ("| `EVALUATOR_KB.md`", "| `tests/`")


def build(output: Path) -> list[str]:
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        for name in FILES:
            data = (SOURCE / name).read_bytes()
            if name == "README.md":
                data = "".join(x for x in data.decode("utf-8").splitlines(True) if not x.startswith(HIDE_ROWS)).encode("utf-8")
            if name == "dlc":
                data = data.replace(b"\r\n", b"\n")   # a shell script must not have Windows line endings
            target = root / "ai-dlc" / name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(data)
        subprocess.run([sys.executable, "-B", str(root / "ai-dlc/tools/dlc.py"), "--dir", str(root), "setup", "--all-agents"],
                       check=True, stdout=subprocess.DEVNULL)
        paths = sorted(p for p in root.rglob("*") if p.is_file() and ".dlc" not in p.relative_to(root).parts)
        output.parent.mkdir(parents=True, exist_ok=True)
        with zipfile.ZipFile(output, "w", zipfile.ZIP_DEFLATED) as z:
            for p in paths:
                info = zipfile.ZipInfo(p.relative_to(root).as_posix(), (2026, 1, 1, 0, 0, 0))
                info.create_system, info.compress_type = 3, zipfile.ZIP_DEFLATED
                info.external_attr = (0o100755 if p.name == "dlc" else 0o100644) << 16
                z.writestr(info, p.read_bytes())
        return [p.relative_to(root).as_posix() for p in paths]


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    print("\n".join(build(Path(sys.argv[1]).resolve())))
