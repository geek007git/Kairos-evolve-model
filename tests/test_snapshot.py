import io
import zipfile
from pathlib import Path

import pytest

from kairos_eval.network import SafeRedirect, github_location
from kairos_eval.snapshot import _archive_snapshot, create_snapshot, redact


def test_freeze_is_inert_and_secrets_are_excluded(tmp_path):
    source = tmp_path / "repo"
    source.mkdir()
    marker = tmp_path / "executed.txt"
    (source / "evil.py").write_text(f"from pathlib import Path\nPath({str(marker)!r}).write_text('executed')\n", encoding="utf-8")
    (source / ".env").write_text("SECRET=never-send-this", encoding="utf-8")
    (source / "node_modules").mkdir()
    (source / "node_modules" / "evil.js").write_text("process.exit()", encoding="utf-8")
    snap = create_snapshot(str(source), "main", tmp_path / "data")
    assert not marker.exists()
    assert not (Path(snap["root"]) / ".env").exists()
    assert snap["commit"].startswith("tree:")
    assert any(m["path"] == "node_modules/" and m["status"] == "excluded" for m in snap["manifest"])
    first = (Path(snap["root"]) / "evil.py").read_text(encoding="utf-8")
    (source / "evil.py").write_text("changed", encoding="utf-8")
    assert (Path(snap["root"]) / "evil.py").read_text(encoding="utf-8") == first


@pytest.mark.parametrize("bad", ["root/../../escape.py", "/absolute.py", "root/x\\escape.py", "root/C:evil.py", "root/CON.txt", "root/trailing./app.py"])
def test_archive_path_attacks_rejected(tmp_path, bad):
    raw = io.BytesIO()
    with zipfile.ZipFile(raw, "w") as archive:
        entry = zipfile.ZipInfo("placeholder")
        # Bypass ZipInfo's Windows normalization so the bytes contain the attack.
        entry.filename = bad
        archive.writestr(entry, "bad")
    with pytest.raises(ValueError):
        _archive_snapshot(raw.getvalue(), tmp_path)
    assert not (tmp_path.parent / "escape.py").exists()


def test_archive_case_collision_rejected(tmp_path):
    raw = io.BytesIO()
    with zipfile.ZipFile(raw, "w") as archive:
        archive.writestr("root/app.py", "x=1")
        archive.writestr("root/APP.py", "x=2")
    with pytest.raises(ValueError, match="colliding"):
        _archive_snapshot(raw.getvalue(), tmp_path)


def test_local_snapshot_cannot_include_own_destination(tmp_path):
    with pytest.raises(ValueError, match="contain"):
        create_snapshot(str(tmp_path), "main", tmp_path / "data")


def test_redaction_preserves_line_numbers():
    source = 'api_key = "sk-abcdefghijklmnop12345"\npassword="super-secret-value"\nnext_line=3'
    clean = redact(source)
    assert "abcdefghijklmnop" not in clean and "super-secret-value" not in clean
    assert len(clean.splitlines()) == len(source.splitlines())


@pytest.mark.parametrize("bad", ["http://github.com/a/b", "https://127.0.0.1/a/b", "https://github.com@localhost/a/b", "https://github.com/a/b/tree/main", "https://github.com/a/b?x=1", "https://github.com/../b"])
def test_only_canonical_github_urls(bad):
    with pytest.raises(ValueError):
        github_location(bad)


def test_github_url():
    assert github_location("https://github.com/owner/project.git") == ("owner", "project")


def test_redirect_to_internal_network_blocked():
    from urllib.request import Request
    with pytest.raises(ValueError, match="redirect"):
        SafeRedirect({"api.github.com"}).redirect_request(Request("https://api.github.com/a"), None, 302, "", {}, "http://127.0.0.1/private")


def test_redirect_does_not_forward_github_token_to_codeload():
    from urllib.request import Request

    original = Request("https://api.github.com/repos/owner/repo/zipball/main",
                       headers={"Authorization": "Bearer private-token", "Accept": "application/json"})
    redirect = SafeRedirect({"api.github.com", "codeload.github.com"})
    same_host = redirect.redirect_request(original, None, 302, "", {},
                                          "https://api.github.com/repos/owner/repo/zipball/sha")
    cross_host = redirect.redirect_request(original, None, 302, "", {},
                                           "https://codeload.github.com/owner/repo/zip/sha")

    assert same_host.get_header("Authorization") == "Bearer private-token"
    assert cross_host.get_header("Authorization") is None
    assert cross_host.get_header("Accept") == "application/json"

