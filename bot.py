import os
import requests
import math

TARGET_URL = os.getenv("TARGET_URL")
TOKEN_GAME = os.getenv("TOKEN_GAME")

def kirim_aksi(act_url, headers, nama_aksi, args):
    payload = {"name": nama_aksi, "args": args}
    try:
        res = requests.post(act_url, headers=headers, json=payload, timeout=15)
        hasil = res.json()
        ok = hasil.get("result", {}).get("ok", False)
        print(f"  -> Aksi {nama_aksi} {args}: {'BERHASIL' if ok else 'GAGAL'} | Status {res.status_code}")
        return ok
    except Exception as e:
        print(f"  -> Error saat kirim aksi {nama_aksi}: {e}")
        return False

def jalankan_bot():
    if not TARGET_URL or not TOKEN_GAME:
        print("Error: TARGET_URL atau TOKEN_GAME belum diisi!")
        return

    act_url = TARGET_URL.rsplit("/", 1)[0] + "/act"
    headers = {
        "accept": "*/*",
        "authorization": TOKEN_GAME,
        "content-type": "application/json",
        "user-agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
    }

    try:
        response = requests.get(TARGET_URL, headers=headers, timeout=15)
        data = response.json()
        s = data.get("s", {})
        inv = s.get("inv", {})
        gate = s.get("gate", [])
        repairs = s.get("repairs", [])
        pens = s.get("pens", {})

        # 1. BELI BATU PERBAIKAN BENGKEL
        antre_repair = [r for r in repairs if r.get("state") == "waiting"]
        stok_batu = inv.get("fix_stone_1", 0)
        total_batu_butuh = 0

        for r in antre_repair:
            dur = r.get("piece", {}).get("dur", 0)
            angka_kiri = math.ceil((60 - dur) * 100 / 60)
            total_batu_butuh += math.ceil(angka_kiri / 10)

        kurang_batu = max(0, total_batu_butuh - stok_batu)
        print(f"Bengkel: {len(antre_repair)} antrean | Butuh {total_batu_butuh} batu | Stok {stok_batu} | Kurang {kurang_batu}")

        if kurang_batu > 0:
            for tawaran in sorted(gate, key=lambda x: x.get("price", 999999)):
                if tawaran.get("item") == "fix_stone_1" and tawaran.get("n", 0) > 0:
                    beli_qty = min(tawaran.get("n", 0), kurang_batu)
                    if kirim_aksi(act_url, headers, "gateBuy", [tawaran.get("id"), beli_qty]):
                        kurang_batu -= beli_qty
                        if kurang_batu <= 0:
                            break

        # 2. SIKLUS AYAM (COOP) - SEMBELIH 10/10 & MASUKKAN 2 ANAKAN
        print("\n=== SIKLUS AYAM (COOP) ===")
        ayam_list = pens.get("coop", [])
        sisa_ayam_aktif = 0

        for ayam in ayam_list:
            if ayam.get("wasGrown") and (ayam.get("uses", 0) >= 10 or ayam.get("litters", 0) >= 2):
                kirim_aksi(act_url, headers, "slaughter", ["coop", ayam.get("id")])
            else:
                sisa_ayam_aktif += 1

        butuh_anak_ayam = max(0, 2 - sisa_ayam_aktif)
        stok_chick = inv.get("chick", 0)
        for _ in range(min(butuh_anak_ayam, stok_chick)):
            if kirim_aksi(act_url, headers, "addAnimal", ["chick"]):
                stok_chick -= 1

        # 3. SIKLUS IKAN (POND) - SEMBELIH DEWASA (AGE >= 3) & SISAKAN 2 EKOR
        print("\n=== SIKLUS IKAN (POND) ===")
        ikan_list = pens.get("pond", [])
        print("  Info kolam:", [(i.get("id"), f"age:{i.get('age')}", f"grown:{i.get('wasGrown')}", f"litters:{i.get('litters')}") for i in ikan_list])
        ikan_dewasa = sorted(
            [i for i in ikan_list if i.get("age", 0) >= 3],
            key=lambda x: x.get("litters", 0),
            reverse=True
        )
        boleh_potong_ikan = max(0, len(ikan_list) - 2)
        for ikan in ikan_dewasa[:boleh_potong_ikan]:
            kirim_aksi(act_url, headers, "slaughter", ["pond", ikan.get("id")])

        # 4. SIKLUS BABI (STY) - SEMBELIH DEWASA (AGE >= 4) & SISAKAN 2 EKOR
        print("\n=== SIKLUS BABI (STY) ===")
        babi_list = pens.get("sty", [])
        print("  Info kandang:", [(b.get("id"), f"age:{b.get('age')}", f"grown:{b.get('wasGrown')}", f"litters:{b.get('litters')}") for b in babi_list])
        babi_dewasa = sorted(
            [b for b in babi_list if b.get("age", 0) >= 4],
            key=lambda x: x.get("litters", 0),
            reverse=True
        )
        boleh_potong_babi = max(0, len(babi_list) - 2)
        for babi in babi_dewasa[:boleh_potong_babi]:
            kirim_aksi(act_url, headers, "slaughter", ["sty", babi.get("id")])

    except Exception as e:
        print("Terjadi kesalahan:", e)

if __name__ == "__main__":
    jalankan_bot()
