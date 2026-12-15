"""CafeMatch Pontianak: rekomendasi kafe di Pontianak. Jalankan: python app.py"""
import os
import re
import secrets
from urllib.parse import urlparse
from functools import wraps

from flask import Flask, abort, flash, g, redirect, render_template, request, send_from_directory, session, url_for
from werkzeug.security import check_password_hash, generate_password_hash

import database as db
import recommender as rec
from menu_data import menu_for

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY") or secrets.token_hex(16)
app.jinja_env.filters["rupiah"] = lambda n: "Rp" + f"{n:,}".replace(",", ".")
db.init_db()


def conn():
    if "db" not in g:
        g.db = db.get_db()
    return g.db


@app.teardown_appcontext
def close_db(_):
    d = g.pop("db", None)
    if d:
        d.close()


def current_user():
    uid = session.get("uid")
    return conn().execute("SELECT * FROM users WHERE id=?", (uid,)).fetchone() if uid else None


def login_required(fn):
    @wraps(fn)
    def wrapper(*a, **kw):
        if not current_user():
            flash("Masuk dulu untuk memakai fitur ini.")
            if request.method == "GET":
                nxt = request.full_path.rstrip("?")
            else:
                nxt = urlparse(request.referrer or "").path or url_for("index")
            return redirect(url_for("login", next=nxt))
        return fn(*a, **kw)
    return wrapper


import difflib

PHOTO_DIRS = [os.path.join(app.root_path, "cafes"), os.path.join(app.static_folder, "cafes")]
PHOTO_DIR = PHOTO_DIRS[0]  # dipakai cek_foto.py
PHOTO_EXT = (".jpg", ".jpeg", ".png", ".webp")
GENERIC = {"cafe", "coffee", "coffe", "eatery", "eateries", "and", "pontianak", "roastery", "bar", "kafe"}
# Isi kalau ada kafe yang tidak ketemu otomatis: "nama file tanpa ekstensi (huruf kecil)": "nama kafe di database"
ALIAS = {
    # "elsana": "ELAIA Coffee & Eatery",
}


def _words(s):
    return [w for w in re.split(r"[^a-z0-9]+", s.lower()) if w]


def _photo_files():
    out = {}
    for d in PHOTO_DIRS:
        if os.path.isdir(d):
            for f in os.listdir(d):
                stem, ext = os.path.splitext(f)
                if ext.lower() in PHOTO_EXT:
                    out.setdefault(stem.lower().strip(), (d, f))
    return out


def _match(stem, name):
    if ALIAS.get(stem, "").lower() == name.lower():
        return True
    key = [w for w in _words(stem) if w not in GENERIC] or _words(stem)
    nw = _words(name)
    return bool(key) and all(any(w == x or difflib.SequenceMatcher(None, w, x).ratio() >= 0.8 for x in nw) for w in key)


def cafe_photo(c):
    """URL foto kafe dari folder cafes/. Cocok lewat kata kunci nama, atau <id>.jpg. None jika belum ada."""
    files = _photo_files()
    for stem, (_, f) in files.items():
        if stem == str(c["id"]) or _match(stem, c["name"]):
            return url_for("foto", filename=f)
    return None


@app.route("/foto/<path:filename>")
def foto(filename):
    for d in PHOTO_DIRS:
        if os.path.isfile(os.path.join(d, filename)):
            return send_from_directory(d, filename)
    abort(404)


@app.context_processor
def inject():
    u = current_user()
    saved_ids = {r["cafe_id"] for r in conn().execute("SELECT cafe_id FROM favorites WHERE user_id=?", (u["id"],))} if u else set()
    return {"user": u, "saved_ids": saved_ids, "cafe_photo": cafe_photo, "PURPOSE_LABEL": rec.PURPOSE_LABEL, "FAC_LABEL": rec.FAC_LABEL,
            "ASPECT_LABEL": rec.ASPECT_LABEL}


def prefs_of(u):
    return [p for p in (u["prefs"] or "").split(",") if p] if u else []


def liked_ids(u):
    """Kafe yang disimpan atau diberi rating 4-5 dianggap disukai."""
    if not u:
        return set()
    favs = {r["cafe_id"] for r in conn().execute("SELECT cafe_id FROM favorites WHERE user_id=?", (u["id"],))}
    good = {r["cafe_id"] for r in conn().execute("SELECT cafe_id FROM reviews WHERE user_id=? AND rating>=4", (u["id"],))}
    return favs | good


def ranked(prefs=None, loc=None):
    u = current_user()
    cafes = conn().execute("SELECT * FROM cafes").fetchall()
    stats = rec.compute_stats(cafes, conn().execute("SELECT * FROM reviews").fetchall())
    return rec.rank(cafes, stats, prefs if prefs is not None else prefs_of(u), liked_ids(u), loc)


def to_float(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


@app.route("/")
def index():
    q = request.args.get("q", "").strip().lower()
    purpose = request.args.get("purpose", "")
    sort = request.args.get("sort", "score")
    facs = [f for f in request.args.getlist("fas") if f in rec.FAC_LABEL]
    lat, lng = to_float(request.args.get("lat")), to_float(request.args.get("lng"))
    loc = (lat, lng) if lat is not None and lng is not None else None
    items = ranked([purpose] if purpose in rec.WEIGHTS else None, loc)
    items = [c for c in items
             if (not q or q in f"{c['name']} {c['description']} {c['address'] or ''}".lower())
             and all(c[f] for f in facs)
             and (not request.args.get("open_now") or c["open"])]
    if sort == "distance" and loc:
        items.sort(key=lambda c: c["distance"])
    elif sort == "rating":
        items.sort(key=lambda c: (-c["rating"], -c["n"]))
    elif sort == "price":
        items.sort(key=lambda c: c["price_min"])
    else:
        items.sort(key=lambda c: -c["match"])
    return render_template("index.html", cafes=items, sel=dict(
        q=request.args.get("q", ""), purpose=purpose, sort=sort, facs=facs,
        open_now=bool(request.args.get("open_now")), has_loc=loc is not None,
        lat=lat if loc else "", lng=lng if loc else ""))


@app.route("/cafe/<int:cafe_id>")
def cafe_detail(cafe_id):
    items = ranked()
    c = next((x for x in items if x["id"] == cafe_id), None)
    if not c:
        abort(404)
    similar = rec.similar(c, items)
    u = current_user()
    reviews = conn().execute(
        "SELECT r.*, u.name AS user_name FROM reviews r JOIN users u ON u.id=r.user_id "
        "WHERE cafe_id=? ORDER BY r.created_at DESC, r.id DESC", (cafe_id,)).fetchall()
    mine = saved = None
    if u:
        mine = conn().execute("SELECT * FROM reviews WHERE cafe_id=? AND user_id=?", (cafe_id, u["id"])).fetchone()
        saved = conn().execute("SELECT 1 FROM favorites WHERE cafe_id=? AND user_id=?", (cafe_id, u["id"])).fetchone()
    menu = menu_for(c["name"], c["price_min"], c["price_max"])
    maps = "https://www.google.com/maps/search/?api=1&query=" + (c["name"] + " Pontianak").replace(" ", "+")
    return render_template("cafe_detail.html", c=c, reviews=reviews, mine=mine, saved=bool(saved), maps=maps,
                           similar=similar, menu=menu)


@app.post("/cafe/<int:cafe_id>/review")
@login_required
def review(cafe_id):
    try:
        rating = int(request.form["rating"])
        assert 1 <= rating <= 5
    except (KeyError, ValueError, AssertionError):
        flash("Pilih rating 1 sampai 5.")
        return redirect(url_for("cafe_detail", cafe_id=cafe_id))
    asp = {}
    for a in db.ASPECTS:
        v = request.form.get(a, "")
        asp[a] = int(v) if v.isdigit() and 1 <= int(v) <= 5 else None
    conn().execute(
        "INSERT INTO reviews (cafe_id,user_id,rating,nugas,wifi,colokan,sepi,foto,kopi,harga,comment) "
        "VALUES (?,?,?,?,?,?,?,?,?,?,?) ON CONFLICT(cafe_id,user_id) DO UPDATE SET rating=excluded.rating,"
        "nugas=excluded.nugas,wifi=excluded.wifi,colokan=excluded.colokan,sepi=excluded.sepi,foto=excluded.foto,"
        "kopi=excluded.kopi,harga=excluded.harga,comment=excluded.comment",
        (cafe_id, session["uid"], rating, *[asp[a] for a in db.ASPECTS], request.form.get("comment", "").strip()[:500]))
    conn().commit()
    flash("Terima kasih, ulasanmu tersimpan.")
    return redirect(url_for("cafe_detail", cafe_id=cafe_id))


@app.post("/cafe/<int:cafe_id>/simpan")
@login_required
def toggle_save(cafe_id):
    uid = session["uid"]
    if conn().execute("DELETE FROM favorites WHERE user_id=? AND cafe_id=?", (uid, cafe_id)).rowcount == 0:
        conn().execute("INSERT INTO favorites (user_id,cafe_id) VALUES (?,?)", (uid, cafe_id))
    conn().commit()
    return redirect(request.referrer or url_for("cafe_detail", cafe_id=cafe_id))


@app.route("/rekomendasi")
@login_required
def recommendations():
    u = current_user()
    items = sorted(ranked(), key=lambda c: -c["match"])[:12] if prefs_of(u) or liked_ids(u) else []
    return render_template("recommendations.html", cafes=items)


@app.route("/daftar", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name, email = request.form.get("name", "").strip()[:60], request.form.get("email", "").strip().lower()
        pw = request.form.get("password", "")
        if not name or "@" not in email:
            flash("Isi nama dan email yang valid.")
        elif len(pw) < 8:
            flash("Kata sandi minimal 8 karakter.")
        elif conn().execute("SELECT 1 FROM users WHERE email=?", (email,)).fetchone():
            flash("Email sudah terdaftar. Silakan masuk.")
        else:
            cur = conn().execute("INSERT INTO users (name,email,password_hash) VALUES (?,?,?)",
                                 (name, email, generate_password_hash(pw)))
            conn().commit()
            session["uid"] = cur.lastrowid
            flash("Akun dibuat. Pilih seleramu supaya rekomendasi lebih tepat.")
            return redirect(url_for("profile"))
    return render_template("register.html")


@app.route("/masuk", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        u = conn().execute("SELECT * FROM users WHERE email=?", (email,)).fetchone()
        if not u:
            flash("Email belum terdaftar. Daftar dulu untuk membuat akun.")
        elif not check_password_hash(u["password_hash"], request.form.get("password", "")):
            flash("Kata sandi salah.")
        else:
            session["uid"] = u["id"]
            nxt = request.args.get("next", "")
            return redirect(nxt if nxt.startswith("/") and not nxt.startswith("//") else url_for("index"))
    return render_template("login.html")


@app.route("/keluar")
def logout():
    session.clear()
    return redirect(url_for("index"))


@app.route("/profil", methods=["GET", "POST"])
@login_required
def profile():
    u = current_user()
    if request.method == "POST":
        prefs = [p for p in request.form.getlist("prefs") if p in rec.WEIGHTS]
        name = request.form.get("name", "").strip()[:60] or u["name"]
        conn().execute("UPDATE users SET name=?, prefs=? WHERE id=?", (name, ",".join(prefs), u["id"]))
        conn().commit()
        flash("Profil diperbarui.")
        return redirect(url_for("profile"))
    saved = [c for c in ranked() if c["id"] in {r["cafe_id"] for r in conn().execute(
        "SELECT cafe_id FROM favorites WHERE user_id=?", (u["id"],))}]
    mine = conn().execute("SELECT r.*, c.name AS cafe_name FROM reviews r JOIN cafes c ON c.id=r.cafe_id "
                          "WHERE user_id=? ORDER BY r.created_at DESC", (u["id"],)).fetchall()
    return render_template("profile.html", prefs=prefs_of(u), saved=saved, mine=mine)


if __name__ == "__main__":
    app.run(debug=False)
