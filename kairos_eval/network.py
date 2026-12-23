"""Bounded HTTPS access; redirects cannot escape approved hosts."""

import json
import os
import re
import urllib.error
import urllib.parse
import urllib.request


class SafeRedirect(urllib.request.HTTPRedirectHandler):
    def __init__(self, hosts):
        super().__init__()
        self.hosts = hosts

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        parsed = urllib.parse.urlsplit(newurl)
        if parsed.scheme != "https" or parsed.hostname not in self.hosts or parsed.username or parsed.port not in (None, 443):
            raise ValueError("Network redirect blocked.")
        redirected = super().redirect_request(req, fp, code, msg, headers, newurl)
        if redirected and parsed.hostname != urllib.parse.urlsplit(req.full_url).hostname:
            # urllib copies request headers, including bearer tokens, on redirects.
            redirected.remove_header("Authorization")
        return redirected


def request(url, *, hosts, payload=None, token=None, limit=8_000_000):
    parsed = urllib.parse.urlsplit(url)
    if parsed.scheme != "https" or parsed.hostname not in hosts or parsed.username or parsed.port not in (None, 443):
        raise ValueError("Only approved HTTPS endpoints are allowed.")
    headers = {"User-Agent": "KAIROS-Evaluator/0.1", "Accept": "application/json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    data = None
    if payload is not None:
        data = json.dumps(payload).encode("utf-8")
        headers["Content-Type"] = "application/json"
    opener = urllib.request.build_opener(SafeRedirect(hosts))
    try:
        with opener.open(urllib.request.Request(url, data=data, headers=headers), timeout=120) as response:
            raw = response.read(limit + 1)
            if len(raw) > limit:
                raise ValueError("Network response exceeded the configured size limit.")
            return raw
    except urllib.error.HTTPError as exc:
        # Never include response bodies, request headers or tokens in error reports.
        raise ValueError(f"Remote service returned HTTP {exc.code}. Check permissions, quota and configuration.") from None
    except urllib.error.URLError:
        raise ValueError("Network request failed. Check the connection and retry.") from None


def github_location(url):
    parsed = urllib.parse.urlsplit(url.strip())
    if parsed.scheme != "https" or parsed.netloc.lower() != "github.com" or parsed.query or parsed.fragment:
        raise ValueError("Use an HTTPS GitHub repository URL, such as https://github.com/owner/project.")
    parts = parsed.path.strip("/").split("/")
    if len(parts) != 2 or not all(re.fullmatch(r"[A-Za-z0-9_.-]+", p) and p not in {".", ".."} for p in parts):
        raise ValueError("Enter a repository URL without a branch or file path.")
    return parts[0], parts[1].removesuffix(".git")


def github_archive(url, ref):
    owner, repo = github_location(url)
    if not ref or len(ref) > 200:
        raise ValueError("A commit or branch/ref is required.")
    encoded = urllib.parse.quote(ref, safe="")
    metadata = json.loads(request(f"https://api.github.com/repos/{owner}/{repo}/commits/{encoded}",
                                  hosts={"api.github.com"}, token=os.environ.get("GITHUB_TOKEN")))
    sha = metadata.get("sha", "")
    if not re.fullmatch(r"[0-9a-f]{40}", sha):
        raise ValueError("GitHub did not return a valid commit SHA.")
    raw = request(f"https://api.github.com/repos/{owner}/{repo}/zipball/{sha}",
                  hosts={"api.github.com", "codeload.github.com"}, token=os.environ.get("GITHUB_TOKEN"),
                  limit=50_000_000)
    return sha, raw

