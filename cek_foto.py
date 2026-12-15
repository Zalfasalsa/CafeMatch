import os, re, sqlite3

conn = sqlite3.connect("cafematch.db")
folder = os.path.join("static", "cafes")
print("Folder ada:", os.path.isdir(folder))
print("Isi folder:", os.listdir(folder) if os.path.isdir(folder) else "-")
print()
for cid, name in conn.execute("SELECT id, name FROM cafes ORDER BY id"):
    slug = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")
    ada = [f for f in os.listdir(folder)
           if os.path.splitext(f)[0] in (slug, str(cid))] if os.path.isdir(folder) else []
    print(("OK    " if ada else "BELUM "), f"{cid:>2}", name, "->", ada or f"{slug}.jpg atau {cid}.jpg")