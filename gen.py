"""BIN generator + BIN lookup."""
from __future__ import annotations
import random
import requests


def luhn_ok(n: str) -> bool:
    if not n.isdigit():
        return False
    s, alt = 0, False
    for ch in reversed(n):
        d = ord(ch) - 48
        if alt:
            d *= 2
            if d > 9:
                d -= 9
        s += d
        alt = not alt
    return s % 10 == 0


def _luhn_complete(prefix: str, length: int = 16) -> str:
    body = prefix
    while len(body) < length - 1:
        body += str(random.randint(0, 9))
    for d in range(10):
        cand = body + str(d)
        if luhn_ok(cand):
            return cand
    return body + "0"


def generate_cards(bin_str: str, mm: str | None = None,
                   yy: str | None = None, cvv: str | None = None,
                   amount: int = 10) -> list[str]:
    bin_str = "".join(c for c in bin_str if c.isdigit())
    if len(bin_str) < 6:
        return []
    cards = []
    for _ in range(amount):
        length = 15 if bin_str.startswith("3") else 16
        prefix = bin_str[:min(len(bin_str), length - 1)]
        cc = _luhn_complete(prefix, length)
        m = mm or f"{random.randint(1, 12):02d}"
        y = yy or str(random.randint(2027, 2033))
        c = cvv or f"{random.randint(0, 999):03d}"
        cards.append(f"{cc}|{m}|{y}|{c}")
    return cards


def bin_lookup(bin_num: str) -> dict:
    try:
        r = requests.get(
            f"https://lookup.binlist.net/{bin_num}",
            headers={"Accept-Version": "3", "User-Agent": "Mozilla/5.0"},
            timeout=8,
        )
        if r.status_code == 429:
            return {"error": "RATE_LIMIT"}
        d = r.json()
        return {
            "scheme": d.get("scheme", "UNKNOWN").upper(),
            "type": d.get("type", "UNKNOWN").upper(),
            "level": d.get("brand", "UNKNOWN").upper(),
            "bank": (d.get("bank") or {}).get("name", "GENERIC").upper(),
            "country": (d.get("country") or {}).get("name", "UNKNOWN"),
            "alpha2": (d.get("country") or {}).get("alpha2", "XX"),
            "emoji": (d.get("country") or {}).get("emoji", "🏳"),
            "currency": (d.get("country") or {}).get("currency", "???"),
            "prepaid": bool(d.get("prepaid")),
        }
    except Exception as e:
        return {"error": str(e)}
