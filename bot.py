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
    butuh = sum(math.ceil(math.ceil((60 - r.get("piece", {}).get("dur", 0)) * 100 / 60) / 10) for r in rep)
    kurang = max(0, butuh - inv.get("fix_stone_1", 0))
    print(f"Bengkel: butuh {butuh}, kurang {kurang}")
    for g in sorted(gate, key=lambda x: x.get("price", 999999)):
        if kurang > 0 and g.get("item") == "fix_stone_1" and g.get("n", 0) > 0:
            beli = min(g["n"], kurang)
            if act(url, h, "gateBuy", [g["id"], beli]):
                kurang -= beli

    # 2. AYAM (0/3..3/3, anak 1/2) & 3. IKAN (0/3..3/3, anak 2/3)
    for kandang, item_anak, usia_dewasa, usia_jual in [("coop", "chick", 2, 1), ("pond", "fry_fish", 3, 2)]:
        print(f"\n=== {kandang.upper()} ===")
        lst = pens.get(kandang, [])
        induk = [x for x in lst if x.get("wasGrown") or x.get("age", 0) >= usia_dewasa]
        anak = [x for x in lst if not x.get("wasGrown") and x.get("age", 0) < usia_dewasa]
        if not lst:
            for _ in range(min(2, inv.get(item_anak, 0))):
                act(url, h, "addAnimal", [item_anak])
        elif any(x.get("litters", 0) >= 3 for x in induk):
            for x in induk:
                if x.get("litters", 0) in (0, 3) or x.get("uses", 0) >= 10:
                    act(url, h, "slaughter", [kandang, x["id"]])
            for a in anak[2:]:
                if a.get("age", 0) >= usia_jual:
                    act(url, h, "youngToLot", [kandang, a["id"]])
        elif not induk and len(anak) > 2:
            for a in anak[2:]:
                if a.get("age", 0) >= usia_jual:
                    act(url, h, "youngToLot", [kandang, a["id"]])
        elif any(x.get("litters", 0) in (1, 2) for x in induk):
            for a in anak:
                if a.get("age", 0) >= usia_jual:
                    act(url, h, "youngToLot", [kandang, a["id"]])
        else:
            for x in induk:
                if x.get("uses", 0) >= 10:
                    act(url, h, "slaughter", [kandang, x["id"]])

    # 4. BABI (0/2..2/2, anak 2/4)
    print("\n=== STY ===")
    babi = pens.get("sty", [])
    induk_b = [b for b in babi if b.get("wasGrown") or b.get("age", 0) >= 4]
    anak_b = [b for b in babi if not b.get("wasGrown") and b.get("age", 0) < 4]
    if any(b.get("litters", 0) >= 2 for b in induk_b):
        for b in induk_b:
            if b.get("litters", 0) in (0, 2):
                act(url, h, "slaughter", ["sty", b["id"]])
    elif any(b.get("litters", 0) == 1 for b in induk_b):
        for a in anak_b:
            if a.get("age", 0) >= 2:
                act(url, h, "youngToLot", ["sty", a["id"]])

    print("\nData Market:", s.get("market"))

if __name__ == "__main__":
    main()
