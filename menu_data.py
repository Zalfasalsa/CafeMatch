"""Menu & harga tiap kafe. SEMUA PERKIRAAN, bukan daftar resmi kafe.

Cara kerja: kalau nama kafe ada di MENU di bawah, daftar itu yang dipakai.
Kalau tidak ada, dibuat menu umum bergaya Google Maps (kategori + ukuran Regular/Large/Bottle)
dari kisaran harga kafe (harga_min..harga_max di database.py).

Format isi MENU, satu baris per item (harga dalam rupiah penuh):
    (kategori, nama, 27000)                                   -> satu harga
    (kategori, nama, {"Regular": 27000, "Large": 33000})      -> harga per ukuran
    (kategori, nama, {"Regular": 27000}, "Hot/iced")          -> plus info tambahan
    (kategori, nama, None)                                    -> harga belum diketahui
"""
import difflib
import re

R, L, B, J = "Regular", "Large", "Bottle", "Jumbo"


def _rlj(r, l, j):
    """Harga Kopi Kenangan dalam ribuan (R/L/J) -> rupiah penuh."""
    return {R: r * 1000, L: l * 1000, J: j * 1000}


MENU = {
    "Elsana Coffee": [
        ("Flavored Coffee", "Kopi Susu Elsana", {R: 27000, L: 33000, B: 120000}),
        ("Flavored Coffee", "Kopi Susu Salted Caramel", {R: 27000, L: 33000, B: 120000}),
        ("Flavored Coffee", "Kopi Susu Aren", {R: 27000, L: 33000, B: 120000}),
        ("Flavored Coffee", "Kopi Susu Basic", {R: 20000, L: 26000, B: 100000}),
        ("Flavored Coffee", "Kopi Susu Butterscotch", {R: 27000, L: 33000, B: 120000}, "Hot/iced"),
        ("Flavored Coffee", "Kopi Susu Vanilla", {R: 27000, L: 33000}),
    ],

    # ------------------------------------------------------------------
    # Kopi Kenangan (R = Regular, L = Large, J = Jumbo; dari foto menu)
    # ------------------------------------------------------------------
    "Kopi Kenangan": [
        # Coffee
        ("Coffee", "Kopi Kenangan Mantan", _rlj(19, 25, 35), "Ada ukuran 1 Liter"),
        ("Coffee", "Americano", _rlj(15, 20, 27), "Ada ukuran 1 Liter"),
        ("Coffee", "Avocado Coffee", _rlj(28, 38, 47)),
        ("Coffee", "Caramel Macchiato", _rlj(28, 38, 47), "Baperista's Choice"),
        ("Coffee", "Cappuccino", _rlj(22, 29, 38)),
        ("Coffee", "Dua Shot Iced Shaken", _rlj(28, 38, 47)),
        ("Coffee", "Kopi Dolce", _rlj(22, 29, 38)),
        ("Coffee", "Kopi Kenangan Mantan Boba", _rlj(25, 31, 41)),
        ("Coffee", "Kopi Susu Black Aren", _rlj(21, 30, 39)),
        ("Coffee", "Latte", _rlj(22, 29, 38), "Baperista's Choice, ada 1 Liter"),
        ("Coffee", "Matcha Espresso", _rlj(26, 34, 44), "Ada ukuran 1 Liter"),
        ("Coffee", "Mocha Latte", _rlj(28, 38, 47), "Baperista's Choice"),
        ("Coffee", "Vanilla/Hazelnut/Caramel Latte", _rlj(26, 34, 43), "Baperista's Choice"),

        # Tea Blend
        ("Tea Blend", "Earl Grey Tea", _rlj(15, 19, 26)),
        ("Tea Blend", "Lemon Black Tea", _rlj(15, 22, 29)),
        ("Tea Blend", "Raspberry Hibiscus", _rlj(18, 25, 32)),

        # Milk Tea
        ("Milk Tea", "Earl Grey Milk Tea", _rlj(19, 25, 32)),
        ("Milk Tea", "Earl Grey Milk Tea Boba", _rlj(23, 29, 38)),
        ("Milk Tea", "Hazelnut Choco Milk Tea", _rlj(22, 29, 36)),
        ("Milk Tea", "Hazelnut Choco Milk Tea Boba", _rlj(26, 34, 43)),
        ("Milk Tea", "Kenangan Milk Tea", _rlj(19, 25, 32)),
        ("Milk Tea", "Milk Tea Boba", _rlj(23, 29, 38)),
        ("Milk Tea", "Thai Green Tea", {L: 22000, J: 31000}),
        ("Milk Tea", "Thai Tea", {L: 22000, J: 29000}, "Ada ukuran 1 Liter"),

        # Chocolate & Sweets
        ("Chocolate & Sweets", "Avocado Milk", _rlj(24, 34, 43)),
        ("Chocolate & Sweets", "Avocado Caramel", _rlj(28, 38, 47)),
        ("Chocolate & Sweets", "Caramel Dutch Choco", _rlj(28, 38, 47)),
        ("Chocolate & Sweets", "Dutch Chocolate", _rlj(26, 36, 45), "Baperista's Choice"),
        ("Chocolate & Sweets", "Hazelnut Dutch Choco", _rlj(28, 38, 47)),
        ("Chocolate & Sweets", "Matcha Latte", _rlj(22, 29, 39), "Baperista's Choice, ada 1 Liter"),
        ("Chocolate & Sweets", "Milo Dinosaurus", _rlj(22, 29, 38)),
        ("Chocolate & Sweets", "Oreo Shake", _rlj(26, 34, 44), "Baperista's Choice"),
        ("Chocolate & Sweets", "Susu Boba Gula Aren", _rlj(24, 32, 41), "Baperista's Choice"),
        ("Chocolate & Sweets", "Susu Grass Jelly", _rlj(24, 32, 41), "Baperista's Choice"),

        # Oatside Series
        ("Oatside Series", "Oatside Kopi Kenangan Mantan", _rlj(22, 28, 38)),
        ("Oatside Series", "Oatside Boba Gula Aren", _rlj(27, 35, 44)),
        ("Oatside Series", "Oatside Latte", _rlj(25, 32, 41), "Ada ukuran 1 Liter"),
        ("Oatside Series", "Oatside Matcha Latte", _rlj(25, 32, 42), "Ada ukuran 1 Liter"),

        # Upgrade & tambahan
        ("Upgrade", "Upgrade Juwara Beans", 2000, "Tambahan harga"),
        ("Upgrade", "Upgrade Oatside", 3000, "Tambahan harga"),
        ("Additional (+6rb)", "Sauce Salted Caramel", 6000),
        ("Additional (+6rb)", "Syrup Caramel", 6000),
        ("Additional (+6rb)", "Syrup Hazelnut", 6000),
        ("Additional (+6rb)", "Syrup Vanilla", 6000),
        ("Additional (+6rb)", "Golden Boba", 6000),
        ("Additional (+6rb)", "Grass Jelly", 6000),
        ("Additional (+6rb)", "Oreo", 6000),
        ("Additional (+6rb)", "Gula Aren", 6000),
        ("Additional (+6rb)", "Kenangan Blend Shot", 6000),
        ("Additional (+6rb)", "Juwara Beans Shot", 6000),
    ],

    # ------------------------------------------------------------------
    # Nordu Coffee & Eatery (dari foto menu; resolusi foto kecil, harga
    # banyak yang dibaca perkiraan -> cek ulang bila ada foto lebih jelas)
    # ------------------------------------------------------------------
    "Nordu Coffee": [
        # Oat Milk
        ("Oat Milk", "Kyoto Latte", 29000),
        ("Oat Milk", "Mr. Angelo", 29000),
        ("Oat Milk", "Premium Matcha Latte", 35000),

        # Signature Series
        ("Signature Series", "Senja Latte", 25000),
        ("Signature Series", "Rindu Latte", 25000),
        ("Signature Series", "Kado Latte", 25000),
        ("Signature Series", "UDR Latte", 25000),
        ("Signature Series", "Turkish Salt Latte", 25000),
        ("Signature Series", "Coconut Latte", 25000),
        ("Signature Series", "Creme Brulee", 25000),
        ("Signature Series", "Cheese Cake Latte", 25000),
        ("Signature Series", "Tore Violette", 25000),
        ("Signature Series", "Sweet Red Velvet", 25000),

        # Coffee Series
        ("Coffee Series", "Es Kopi Susu Nordu", 18000, "Hot/iced"),
        ("Coffee Series", "Black Coffee", 15000, "Hot/iced"),
        ("Coffee Series", "Espresso", 12000, "Hot/iced"),
        ("Coffee Series", "Flavored Americano", 22000, "Hot/iced"),
        ("Coffee Series", "Coffee Latte", 25000, "Hot/iced"),
        ("Coffee Series", "Cappuccino", 25000, "Hot/iced"),

        # Non Coffee
        ("Non Coffee", "Blackcurrant", 25000),
        ("Non Coffee", "Strawberry Bomb", 25000),
        ("Non Coffee", "Lychee/Orange Yakult", 25000),
        ("Non Coffee", "Orange Yellow Boil", 25000),
        ("Non Coffee", "Lemon Plum Squash", 25000),
        ("Non Coffee", "Cream Tea Nordu", 25000),
        ("Non Coffee", "Brown Sugar Boba Milk Tea", 25000),
        ("Non Coffee", "Lemon Tea / Orange Tea / Mango Tea", 25000),
        ("Non Coffee", "Lychee Punch", 25000),
        ("Non Coffee", "Tropical Nanong", 25000),
        ("Non Coffee", "Lemon Tea", 20000),
        ("Non Coffee", "Strawberry Latte", 25000),
        ("Non Coffee", "Dutch Chocolate", 25000, "Hot/iced"),
        ("Non Coffee", "Hazelnut Chocolate", 25000, "Hot/iced"),
        ("Non Coffee", "Matcha Latte", 25000, "Hot/iced"),
        ("Non Coffee", "Grass Jelly Latte", 25000),
        ("Non Coffee", "Milk Latte Dino", 25000),
        ("Non Coffee", "Brown Sugar Boba Latte", 25000),
        ("Non Coffee", "Affogato", 25000),

        # Toast
        ("Toast", "Black Burger", 25000),
        ("Toast", "Toast Rajadang", 25000),

        # Snack
        ("Snack", "Sweet Potato", 20000),
        ("Snack", "Fluffy Goreng Classic", 20000),
        ("Snack", "Otak-Otak BBQ", 20000),
        ("Snack", "Dragon Ball", 20000),
        ("Snack", "BBQ Chicken Wing", 25000),
        ("Snack", "Banana Crispy Original", 20000),
        ("Snack", "Banana Crispy Chocolate", 22000),
        ("Snack", "Banana Crispy Special", 25000),
        ("Snack", "Cilung Kuah Chili Oil", 20000),
        ("Snack", "Cilung Goreng-Goreng", 20000),
        ("Snack", "Ayam Pop-Pop", 25000),
        ("Snack", "French Fries", 20000),
        ("Snack", "Singkong Classic", 20000),

        # Food
        ("Food", "Sup Iga Bapi", 37000),
        ("Food", "Spaghetti Aglio Olio", 30000),
        ("Food", "Nasi Goreng Ayam", 27000),
        ("Food", "Nasi Goreng Smoke Beef", 30000),
        ("Food", "Nasi Goreng Nordu", 27000),
        ("Food", "Nasi Goreng Kampung", 25000),
        ("Food", "Nasi Gila", 27000),
        ("Food", "Paket Ayam Sambal Matah", 30000),
        ("Food", "Paket Ayam Goreng Jombro", 30000),
        ("Food", "Paket Ayam Geprek", 27000),

        # Semangkok
        ("Semangkok", "Yoshinku Beef Bowl", 27000),
        ("Semangkok", "Teriyaki Beef Bowl", 27000),
        ("Semangkok", "Teriyaki Chicken Bowl", 25000),
        ("Semangkok", "Honey Garlic Chicken", 25000),
        ("Semangkok", "Chicken Nugget Bowl", 22000),

        # Dimsum (semua varian 25K)
        ("Dimsum", "Bao Ungu", 25000),
        ("Dimsum", "Bao Pandan", 25000),
        ("Dimsum", "Bao Gula Aren", 25000),
        ("Dimsum", "Udang Keju", 25000),
        ("Dimsum", "Shanghai Crystal", 25000),
        ("Dimsum", "Siew Mai", 25000),
        ("Dimsum", "Cakar Ayam", 25000),
        ("Dimsum", "Chicken Roll", 25000),
        ("Dimsum", "Siew Lumpia", 25000),
        ("Dimsum", "Hakau", 25000),
        ("Dimsum", "Japan Crab", 25000),
        ("Dimsum", "Xiao Long Bao", 25000),
    ],
}

# Nama lain untuk Nordu (di Instagram: @kopinomordua)
MENU["Kopi Nordu"] = MENU["Nordu Coffee"]

# Kafe yang dianggap warkop (menu lebih sederhana, tanpa ukuran).
# "kopi kenangan" sudah punya menu sendiri di MENU, jadi tidak dipakai lagi di sini.
_WARKOP = ("warkop", "kopi tiam", "weng")
_T_WARKOP = [("Minuman", "Kopi hitam", 0.0), ("Minuman", "Kopi susu", 0.1), ("Minuman", "Teh tarik", 0.1),
             ("Minuman", "Es teh manis", 0.0), ("Minuman", "Es jeruk", 0.1), ("Makanan", "Pisang goreng", 0.3),
             ("Makanan", "Roti bakar", 0.4), ("Makanan", "Mi instan telur", 0.55)]

# Menu kafe: (kategori, nama, posisi harga 0=harga_min..1=harga_max, ukuran, info)
# ukuran: "RLB" = Regular/Large/Bottle, "RL" = Regular/Large, "" = satu harga
_T_CAFE = [
    ("Flavored Coffee", "Kopi Susu Basic", 0.0, "RLB", None),
    ("Flavored Coffee", "Kopi Susu Aren", 0.2, "RLB", None),
    ("Flavored Coffee", "Kopi Susu Salted Caramel", 0.25, "RLB", None),
    ("Flavored Coffee", "Kopi Susu Butterscotch", 0.25, "RLB", "Hot/iced"),
    ("Flavored Coffee", "Kopi Susu Vanilla", 0.25, "RL", None),
    ("Classic Coffee", "Americano", 0.05, "RL", "Hot/iced"),
    ("Classic Coffee", "Cafe Latte", 0.3, "RL", "Hot/iced"),
    ("Classic Coffee", "Cappuccino", 0.3, "RL", "Hot/iced"),
    ("Non Coffee", "Es Teh Lemon", 0.05, "RL", None),
    ("Non Coffee", "Matcha Latte", 0.4, "RL", "Hot/iced"),
    ("Non Coffee", "Chocolate", 0.35, "RL", "Hot/iced"),
    ("Makanan", "Kentang Goreng", 0.55, "", None),
    ("Makanan", "Roti Bakar", 0.5, "", None),
    ("Makanan", "Nasi Goreng", 1.0, "", None),
]


def _norm(name):
    return re.sub(r"[^a-z0-9]", "", (name or "").lower())


def _k(value):
    """Bulatkan ke ribuan terdekat."""
    return int(round(value / 1000.0)) * 1000


def _find(name):
    keys = {_norm(k): k for k in MENU}
    k = _norm(name)
    if not k:
        return None
    if k in keys:
        return keys[k]
    # nama di database sering lebih panjang/pendek (mis. "Elsana Coffee Untan")
    for nk, orig in keys.items():
        if len(nk) >= 6 and (k.startswith(nk) or nk.startswith(k)):
            return orig
    close = difflib.get_close_matches(k, keys, n=1, cutoff=0.85)
    return keys[close[0]] if close else None


def _generic(name, lo, hi):
    if any(w in (name or "").lower() for w in _WARKOP):
        return [(c, n, _k(lo + f * (hi - lo))) for c, n, f in _T_WARKOP]
    items = []
    for cat, item, f, sizes, info in _T_CAFE:
        base = _k(lo + f * (hi - lo))
        if sizes == "RLB":
            prices = {R: base, L: _k(base * 1.22), B: _k(base * 4.4)}
        elif sizes == "RL":
            prices = {R: base, L: _k(base * 1.22)}
        else:
            prices = base
        items.append((cat, item, prices, info))
    return items


def menu_for(name, price_min=None, price_max=None):
    """Kembalikan {kategori: [{'name','price','prices','info'}]} untuk satu kafe.

    prices = dict ukuran->harga (atau None bila hanya satu harga),
    price  = harga terendah, dipakai bila prices kosong.
    """
    hit = _find(name)
    items = MENU.get(hit) if hit else None
    if not items:
        lo, hi = int(price_min or 15000), int(price_max or 40000)
        items = _generic(name, lo, hi)
    out = {}
    for row in items:
        cat, item, price = row[0], row[1], row[2]
        info = row[3] if len(row) > 3 else None
        prices = price if isinstance(price, dict) else None
        single = min(prices.values()) if prices else price
        out.setdefault(cat, []).append(
            {"name": item, "price": single, "prices": prices, "info": info})
    return out