"""RAM-only storage. Restart pe reset ho jayega."""
from __future__ import annotations
import time
from collections import defaultdict, deque

from config import COOLDOWN_SECONDS, SINGLE_HOURLY_LIMIT, MASS_HOURLY_LIMIT

# user_id -> list of proxy dicts
PROXIES: dict[int, list[dict]] = defaultdict(list)

# user_id -> {"banned": bool, "reason": str, "ts": float}
BANS: dict[int, dict] = {}

# user_id -> {"single": deque, "mass": deque, "checked": int}
STATS: dict[int, dict] = defaultdict(lambda: {
    "single": deque(),
    "mass": deque(),
    "checked": 0,
})

# user_id -> extra limit (admin /increase se)
EXTRA_LIMIT: dict[int, int] = defaultdict(int)

# user_id -> cancelled flag (for /cancel)
CANCELLED: set[int] = set()

# user_id -> {"single": float, "mass": float} cooldown timestamps
COOLDOWN: dict[int, dict] = defaultdict(lambda: {"single": 0.0, "mass": 0.0})

# active processing users
PROCESSING: set[int] = set()

# start time
START_TIME = time.time()

# auth cache
AUTH_CACHE = {"auth": None, "merch": None, "ts": 0.0}
AUTH_TTL = 600


def is_admin(uid: int, admin_id: int) -> bool:
    return uid == admin_id


def is_banned(uid: int) -> bool:
    return BANS.get(uid, {}).get("banned", False)


def ban_user(uid: int, reason: str = "banned by admin") -> None:
    BANS[uid] = {"banned": True, "reason": reason, "ts": time.time()}


def unban_user(uid: int) -> None:
    BANS.pop(uid, None)


def reset_user(uid: int) -> None:
    STATS[uid] = {"single": deque(), "mass": deque(), "checked": 0}
    EXTRA_LIMIT[uid] = 0
    COOLDOWN[uid] = {"single": 0.0, "mass": 0.0}


def increase_limit(uid: int, n: int) -> None:
    EXTRA_LIMIT[uid] += n


def can_single(uid: int, admin: bool) -> tuple[bool, int]:
    if admin:
        return True, 0
    now = time.time()
    cd = COOLDOWN[uid]["single"]
    left = COOLDOWN_SECONDS - (now - cd)
    if left > 0:
        return False, int(left) + 1
    dq = STATS[uid]["single"]
    while dq and now - dq[0] > 3600:
        dq.popleft()
    limit = SINGLE_HOURLY_LIMIT + EXTRA_LIMIT[uid]
    if len(dq) >= limit:
        return False, 0
    return True, 0


def can_mass(uid: int, admin: bool, count: int) -> tuple[bool, int]:
    if admin:
        return True, 0
    now = time.time()
    dq = STATS[uid]["mass"]
    while dq and now - dq[0] > 3600:
        dq.popleft()
    limit = MASS_HOURLY_LIMIT + EXTRA_LIMIT[uid]
    if len(dq) + count > limit:
        return False, limit - len(dq)
    return True, 0


def mark_single(uid: int) -> None:
    now = time.time()
    COOLDOWN[uid]["single"] = now
    STATS[uid]["single"].append(now)
    STATS[uid]["checked"] += 1


def mark_mass(uid: int, count: int) -> None:
    now = time.time()
    for _ in range(count):
        STATS[uid]["mass"].append(now)
    STATS[uid]["checked"] += count


def is_cancelled(uid: int) -> bool:
    return uid in CANCELLED


def set_cancel(uid: int) -> None:
    CANCELLED.add(uid)


def clear_cancel(uid: int) -> None:
    CANCELLED.discard(uid)
