"""Mesin rekomendasi CafeMatch: skor sesuai tujuan + kemiripan dengan kafe yang kamu suka."""
import math
from datetime import datetime, timedelta, timezone

from database import ASPECTS, FACILITIES

PURPOSE_LABEL = {
    "nugas": "Nugas / kerja (WFC)", "nongkrong": "Ngobrol santai", "foto": "Foto & estetik",
    "musik": "Live music", "kopi": "Kopi specialty", "keluarga": "Ramah keluarga",
    "meeting": "Meeting", "murah": "Hemat",
}
WEIGHTS = {
    "nugas": {"nugas": 3, "wifi": 3, "colokan": 3, "sepi": 2, "harga": 1, "kopi": 0.5},
    "nongkrong": {"kopi": 2, "foto": 1, "harga": 1.5, "sepi": 0.5, "wifi": 0.5},
    "foto": {"foto": 4, "kopi": 1, "sepi": 0.5, "harga": 0.5},
    "musik": {"kopi": 1, "foto": 1, "harga": 1},
    "kopi": {"kopi": 4, "harga": 1, "foto": 0.5, "sepi": 0.5},
    "keluarga": {"sepi": 1, "harga": 1.5, "kopi": 0.5, "foto": 0.5},
    "meeting": {"sepi": 3, "wifi": 2.5, "colokan": 2, "nugas": 1.5, "kopi": 1, "harga": 0.5},
    "murah": {"harga": 4, "kopi": 2, "nugas": 0.5},
}
# Fasilitas yang menambah skor untuk tujuan tertentu, dan seberapa besar pengaruhnya.
BONUS = {
    "nugas": (["colokan", "ac", "mushola"], 0.2), "foto": (["outdoor"], 0.1),
    "nongkrong": (["parkir", "outdoor"], 0.1), "meeting": (["ac", "colokan", "parkir"], 0.2),
    "musik": (["live_music", "outdoor"], 0.45), "keluarga": (["family", "parkir", "ac"], 0.35),
}
FAC_LABEL = {
    "colokan": "Colokan", "ac": "AC", "outdoor": "Outdoor", "smoking": "Smoking area", "parkir": "Parkir",
    "mushola": "Mushola", "buka24": "24 jam", "live_music": "Live music", "family": "Ramah keluarga",
}
ASPECT_LABEL = {"nugas": "Nugas", "wifi": "WiFi", "colokan": "Colokan", "sepi": "Tenang",
                "foto": "Foto", "kopi": "Kopi", "harga": "Harga (5 = murah)"}
PRIOR_WEIGHT = 3  # seberapa kuat skor awal dibanding ulasan pengunjung


def haversine(lat1, lng1, lat2, lng2):
    r = math.pi / 180
    dp, dl = (lat2 - lat1) * r, (lng2 - lng1) * r
    a = math.sin(dp / 2) ** 2 + math.cos(lat1 * r) * math.cos(lat2 * r) * math.sin(dl / 2) ** 2
    return 2 * 6371 * math.asin(math.sqrt(a))


def is_open(c):
    if c["buka24"]:
        return True
    now = datetime.now(timezone(timedelta(hours=7)))  # WIB
    cur = now.hour * 60 + now.minute
    to_min = lambda s: int(s[:2]) * 60 + int(s[3:])
    o, cl = to_min(c["open_time"]), to_min(c["close_time"])
    return (cur >= o or cur < cl) if cl <= o else (o <= cur < cl)


def compute_stats(cafes, reviews):
    """Gabungkan skor awal dengan ulasan nyata (rata-rata berbobot)."""
    by = {}
    for r in reviews:
        by.setdefault(r["cafe_id"], []).append(r)
    out = {}
    for c in cafes:
        rs = by.get(c["id"], [])
        aspects = {}
        for a in ASPECTS:
            vals = [r[a] for r in rs if r[a] is not None]
            aspects[a] = round((c["a_" + a] * PRIOR_WEIGHT + sum(vals)) / (PRIOR_WEIGHT + len(vals)), 2)
        prior = sum(c["a_" + a] for a in ASPECTS) / len(ASPECTS)
        rating = round((prior * PRIOR_WEIGHT + sum(r["rating"] for r in rs)) / (PRIOR_WEIGHT + len(rs)), 1)
        out[c["id"]] = {"n": len(rs), "rating": rating, "aspects": aspects}
    return out


def purpose_score(stat, c, p):
    w = WEIGHTS[p]
    score = (sum(stat["aspects"][a] * wt for a, wt in w.items()) / sum(w.values()) - 1) / 4
    if p in BONUS:
        keys, share = BONUS[p]
        score = score * (1 - share) + share * sum(c[k] for k in keys) / len(keys)
    if p in ("nugas", "meeting"):
        score = score * 0.9 + 0.1 * min(c["wifi_mbps"] / 50, 1)
    return score * 100


def _vector(c, stat):
    return ([(stat["aspects"][a] - 1) / 4 for a in ASPECTS] + [c[f] for f in FACILITIES]
            + [min(c["wifi_mbps"] / 60, 1)])


def _cosine(a, b):
    na, nb = math.sqrt(sum(x * x for x in a)), math.sqrt(sum(x * x for x in b))
    return sum(x * y for x, y in zip(a, b)) / (na * nb) if na and nb else 0


def rank(cafes, stats, prefs=(), liked=(), loc=None):
    """Kembalikan daftar kafe (dict) lengkap dengan skor 'match', alasan, jarak, dan statistik."""
    vecs = {c["id"]: _vector(c, stats[c["id"]]) for c in cafes}
    liked_vecs = [vecs[i] for i in liked if i in vecs]
    profile = [sum(col) / len(liked_vecs) for col in zip(*liked_vecs)] if liked_vecs else None
    prefs = [p for p in prefs if p in WEIGHTS]
    items = []
    for c in cafes:
        st = stats[c["id"]]
        ps = {p: purpose_score(st, c, p) for p in prefs}
        base = sum(ps.values()) / len(ps) if ps else (st["rating"] - 1) / 4 * 100
        sim = _cosine(profile, vecs[c["id"]]) * 100 if profile else None
        score = base if sim is None else 0.7 * base + 0.3 * sim
        reason = None
        if ps:
            p, v = max(ps.items(), key=lambda kv: kv[1])
            if v >= 60:
                reason = "Cocok untuk " + PURPOSE_LABEL[p].split(" (")[0].lower()
        if not reason and sim and sim >= 93 and c["id"] not in liked:
            reason = "Mirip kafe yang kamu suka"
        d = dict(c)
        d.update(
            match=max(0, min(100, round(score))), reason=reason, rating=st["rating"], n=st["n"],
            aspects=st["aspects"], open=is_open(c), facilities=[f for f in FACILITIES if c[f]],
            distance=haversine(loc[0], loc[1], c["lat"], c["lng"]) if loc else None,
        )
        items.append(d)
    return items


def similar(c, items, n=3):
    """Kafe lain yang paling mirip dengan kafe c (aspek, fasilitas, WiFi)."""
    vec = lambda x: ([(x["aspects"][a] - 1) / 4 for a in ASPECTS] + [x[f] for f in FACILITIES]
                     + [min(x["wifi_mbps"] / 60, 1)])
    v = vec(c)
    others = sorted(((_cosine(v, vec(x)), x) for x in items if x["id"] != c["id"]), key=lambda t: -t[0])
    return [x for _, x in others[:n]]
