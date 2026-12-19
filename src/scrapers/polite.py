"""Polite HTTP fetcher: robots.txt check, rate limit, disk cache."""
import hashlib
import time
from pathlib import Path
from urllib.parse import urlparse
from urllib.robotparser import RobotFileParser

import requests

USER_AGENT = "steam-localization-analysis/0.1 (student portfolio project; https://github.com/CreamCheese-dev/steam-localization-analysis)"
CACHE_DIR = Path("data/raw/cache")
MIN_DELAY = 3.0  # seconds between requests to the same host

_last_request = {}
_robots = {}


def _allowed(url):
    parts = urlparse(url)
    host = f"{parts.scheme}://{parts.netloc}"
    if host not in _robots:
        rp = RobotFileParser()
        try:
            resp = requests.get(f"{host}/robots.txt",
                                headers={"User-Agent": USER_AGENT}, timeout=30)
            if resp.status_code == 200:
                rp.parse(resp.text.splitlines())
            else:
                rp.allow_all = True  # no usable robots.txt
        except Exception:
            rp.allow_all = True
        _robots[host] = rp
    return _robots[host].can_fetch(USER_AGENT, url)


def _cache_path(url):
    return CACHE_DIR / (hashlib.sha256(url.encode()).hexdigest() + ".html")


def fetch(url, params=None, delay=MIN_DELAY):
    """Return page text, from cache if available. Raises if robots.txt disallows."""
    full = requests.Request("GET", url, params=params).prepare().url
    path = _cache_path(full)
    if path.exists():
        return path.read_text(encoding="utf-8")

    if not _allowed(full):
        raise PermissionError(f"robots.txt disallows {full}")

    host = urlparse(full).netloc
    wait = delay - (time.time() - _last_request.get(host, 0))
    if wait > 0:
        time.sleep(wait)

    resp = requests.get(full, headers={"User-Agent": USER_AGENT}, timeout=30)
    _last_request[host] = time.time()
    resp.raise_for_status()

    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    path.write_text(resp.text, encoding="utf-8")
    return resp.text