"""Proxy testing + management (RAM only)."""
from __future__ import annotations
import asyncio
import re
import time
import requests

import storage
from config import REQUEST_TIMEOUT

_PROXY_RE = re.compile(
    r"^(?P<host>[A-Za-z0-9.\-]+):(?P<port>\d{1,5})(?::(?P<user>[^:]+):(?P<pass>.+))?$"
)


def parse_proxy(raw: str) -> dict | None:
    raw = raw.strip()
    m = _PROXY_RE.match(raw)
    if not m:
        return None
    host, port = m.group("host"), int(m.group("port"))
    user, pw = m.group("user"), m.group("pass")
    if user and pw:
        url = f"http://{user}:{pw}@{host}:{port}"
    else:
        url = f"http://{host}:{port}"
    return {"raw": raw, "host": host, "port": port, "user": user, "pass": pw, "url": url}


def mask_proxy(p: dict) -> str:
    if p.get("user"):
        return f"{p['host']}:{p['port']}:{p['user'][:2]}***:***"
    return f"{p['host']}:{p['port']}"


def _test_sync(p: dict) -> dict:
    proxies = {"http": p["url"], "https": p["url"]}
    t0 = time.time()
    try:
        r = requests.get(
            "https://api.ipify.org?format=json",
            proxies=proxies,
            timeout=REQUEST_TIMEOUT,
            headers={"User-Agent": "Mozilla/5.0"},
        )
        if r.status_code != 200:
            return {"ok": False, "error": f"HTTP {r.status_code}"}
        ip = r.json().get("ip", "unknown")
        ping = (time.time() - t0) * 1000
        country = "Unknown"
        try:
            c = requests.get(
                f"https://ipapi.co/{ip}/country_name/",
                timeout=6,
                headers={"User-Agent": "Mozilla/5.0"},
            )
            if c.status_code == 200 and c.text.strip():
                country = c.text.strip()
        except Exception:
            pass
        return {"ok": True, "ip": ip, "ping": ping, "country": country}
    except requests.exceptions.ProxyError:
        return {"ok": False, "error": "Could not connect to proxy (wrong host/port, invalid credentials, or dead proxy)."}
    except requests.exceptions.ConnectTimeout:
        return {"ok": False, "error": "Proxy connection timed out."}
    except requests.exceptions.ReadTimeout:
        return {"ok": False, "error": "Proxy read timed out."}
    except Exception as e:
        return {"ok": False, "error": str(e)}


async def test_proxy(p: dict) -> dict:
    loop = asyncio.get_event_loop()
    return await loop.run_in_executor(None, _test_sync, p)


def add_proxy(uid: int, p: dict) -> None:
    existing = storage.PROXIES[uid]
    if any(x["raw"] == p["raw"] for x in existing):
        return
    existing.append(p)


def remove_proxy(uid: int, raw: str) -> bool:
    lst = storage.PROXIES[uid]
    before = len(lst)
    storage.PROXIES[uid] = [x for x in lst if x["raw"] != raw]
    return len(storage.PROXIES[uid]) < before


def remove_all(uid: int) -> int:
    n = len(storage.PROXIES[uid])
    storage.PROXIES[uid] = []
    return n


def get_proxies(uid: int) -> list[dict]:
    return storage.PROXIES[uid]


def build_proxies_dict(uid: int) -> dict | None:
    lst = storage.PROXIES.get(uid) or []
    if not lst:
        return None
    p = lst[0]
    return {"http": p["url"], "https": p["url"]}
