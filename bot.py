import os, requests, math

TARGET_URL = os.getenv("TARGET_URL")
TOKEN_GAME = os.getenv("TOKEN_GAME")

def act(url, h, name, args):
    try:
        r = requests.post(url, headers=h, json={"name": name, "args": args}, timeout=15)
        ok = r.json().get("result", {}).get("ok", False)
        print(f"  -> {name} {args}: {'BERHASIL' if ok else 'GAGAL'}")
        return ok
    except Exception as e:
        print(f"  -> Error {name}: {e}")
        return False

def beli_item(url, h, inv, gate, item, butuh):
    kurang = max(0, butuh - inv.get(item, 0))
    if kurang <= 0:
        return
    for g in sorted(gate, key=lambda x: x.get("price", 999999)):
        if kurang > 0 and g.get("item") == item and g.get("n", 0) > 0:
            beli = min(g["n"], kurang)
            if act(url, h, "gateBuy", [g["id"], beli]):
                kurang -= beli
                inv[item] = inv.get(item, 0) + beli

def main():
    if not TARGET_URL or not TOKEN_GAME:
        print("TARGET_URL / TOKEN_GAME kosong!")
        return
    url = TARGET_URL.rsplit("/", 1)[0] + "/act"
    h = {"accept": "*/*", "authorization": TOKEN_GAME, "content-type": "application/json"}
    s = requests.get(TARGET_URL, headers=h, timeout=15).json().get("s", {})
    inv, gate, pens = s.get("inv", {}), s.get("gate", []), s.get("pens", {})

    # 1. BENGKEL
    rep = [r for r in s.get("repairs", []) if r.get("state") == "waiting"]
    butuh_batu = sum(math.ceil(math.ceil((60 - r.get("piece", {}).get("dur", 0)) * 100 / 60) / 10) for r in rep)
    print(f"Bengkel: butuh {butuh_batu}, stok {inv.get('fix_stone_1', 0)}")
    beli_item(url, h, inv, gate, "fix_stone_1", butuh_batu)

    # 2. AYAM (0/3..3/3, anak 1/2; jika tua semua -> sembelih semua & isi 2 baru/beli)
    print("\n=== AYAM (COOP) ===")
    ayam = pens.get("coop", [])
    induk_a = [x for x in ayam if x.get("wasGrown") or x.get("age", 0) >= 2]
    anak_a = [x for x in ayam if not x.get("wasGrown") and x.get("age", 0) < 2]

    if induk_a and not anak_a and all(x.get("litters", 0) >= 3 or x.get("uses", 0) >= 10 for x in induk_a):
        for x in induk_a:
            act(url, h, "slaughter", ["coop", x["id"]])
        ayam = []
    elif any(x.get("litters", 0) >= 3 for x in induk_a):
        for x in induk_a:
            if x.get("litters", 0) in (0, 3) or x.get("uses", 0) >= 10:
                act(url, h, "slaughter", ["coop", x["id"]])
        for a in anak_a[2:]:
            if a.get("age", 0) >= 1:
                act(url, h, "youngToLot", ["coop", a["id"]])
    elif not induk_a and len(anak_a) > 2:
        for a in anak_a[2:]:
            if a.get("age", 0) >= 1:
                act(url, h, "youngToLot", ["coop", a["id"]])
    elif any(x.get("litters", 0) in (1, 2) for x in induk_a):
        for a in anak_a:
            if a.get("age", 0) >= 1:
                act(url, h, "youngToLot", ["coop", a["id"]])

    if not ayam:
        beli_item(url, h, inv, gate, "chick", 2)
        for _ in range(min(2, inv.get("chick", 0))):
            if act(url, h, "addAnimal", ["chick"]):
                inv["chick"] -= 1

    # 3. IKAN (0/3..3/3, anak 2/3) & 4. BABI (0/2..2/2, anak 2/4)
    # Jika tua semua tanpa anakan -> sisakan 2 paling tua, sisanya sembelih
    aturan = [
        ("pond", 3, 2, 3),
        ("sty", 4, 2, 2),
    ]
    for kandang, usia_dewasa, usia_jual, max_litter in aturan:
        print(f"\n=== {kandang.upper()} ===")
        lst = pens.get(kandang, [])
        induk = [x for x in lst if x.get("wasGrown") or x.get("age", 0) >= usia_dewasa]
        anak = [x for x in lst if not x.get("wasGrown") and x.get("age", 0) < usia_dewasa]

        if induk and not anak and all(x.get("litters", 0) >= max_litter for x in induk):
            urut_tua = sorted(induk, key=lambda x: (x.get("litters", 0), x.get("age", 0)), reverse=True)
            for x in urut_tua[2:]:
                act(url, h, "slaughter", [kandang, x["id"]])
        elif any(x.get("litters", 0) >= max_litter for x in induk):
            for x in induk:
                if x.get("litters", 0) in (0, max_litter):
                    act(url, h, "slaughter", [kandang, x["id"]])
            for a in anak[2:]:
                if a.get("age", 0) >= usia_jual:
                    act(url, h, "youngToLot", [kandang, a["id"]])
        elif not induk and len(anak) > 2:
            for a in anak[2:]:
                if a.get("age", 0) >= usia_jual:
                    act(url, h, "youngToLot", [kandang, a["id"]])
        elif any(1 <= x.get("litters", 0) < max_litter for x in induk):
            for a in anak:
                if a.get("age", 0) >= usia_jual:
                    act(url, h, "youngToLot", [kandang, a["id"]])

    print("\nData Market:", s.get("market"))

if __name__ == "__main__":
    main()
