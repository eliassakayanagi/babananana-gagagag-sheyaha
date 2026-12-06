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

        # 1. Hitung & Beli Batu Perbaikan Bengkel
        antre_repair = [r for r in repairs if r.get("state") == "waiting"]
        stok_gudang = inv.get("fix_stone_1", 0)
        print(f"Antrean Perbaikan Bengkel (waiting): {len(antre_repair)} item")

        total_batu_butuh = 0
        for r in antre_repair:
            nama_item = r.get("piece", {}).get("id", "unknown")
            dur = r.get("piece", {}).get("dur", 0)
            angka_kiri = math.ceil((60 - dur) * 100 / 60)
            batu_item = math.ceil(angka_kiri / 10)
            total_batu_butuh += batu_item
            print(f"  * {nama_item}: {angka_kiri}/{stok_gudang} -> butuh {batu_item} batu")

        kurang_batu = max(0, total_batu_butuh - stok_gudang)
        print(f"Total Butuh: {total_batu_butuh} batu | Stok Gudang: {stok_gudang} batu | Kurang: {kurang_batu} batu")

        print("\n=== PROSES BELI OTOMATIS DI GERBANG ===")
        if kurang_batu > 0:
            gate_urut = sorted(gate, key=lambda x: x.get("price", 999999))
            ada_pembelian = False
            for tawaran in gate_urut:
                if tawaran.get("item") == "fix_stone_1" and tawaran.get("n", 0) > 0:
                    tawaran_id = tawaran.get("id")
                    qty_tersedia = tawaran.get("n", 0)
                    harga = tawaran.get("price", 0)

                    beli_qty = min(qty_tersedia, kurang_batu)
                    print(f"- Membeli {beli_qty}x fix_stone_1 (@ {harga} SH)...")
                    if kirim_aksi(act_url, headers, "gateBuy", [tawaran_id, beli_qty]):
                        kurang_batu -= beli_qty
                        ada_pembelian = True

                    if kurang_batu <= 0:
                        break
            if not ada_pembelian:
                print("- Tidak ada tawaran fix_stone_1 di Gerbang saat ini.")
        else:
            print("- Stok gudang sudah cukup, tidak perlu beli.")

        # 2. Siklus Sembelih Hewan Otomatis (slaughter)
        print("\n=== PROSES SEMBELIH HEWAN OTOMATIS ===")
        batas_litters = {"sty": 1, "coop": 1, "pond": 2, "fold": 1}
        ada_sembelih = False

        for kandang, daftar_hewan in pens.items():
            batas = batas_litters.get(kandang, 1)
            for hewan in daftar_hewan:
                if hewan.get("wasGrown") and hewan.get("litters", 0) >= batas:
                    hewan_id = hewan.get("id")
                    jenis = hewan.get("kind")
                    print(f"- Menyembelih {jenis} ID {hewan_id} di kandang {kandang} (sudah beranak {hewan.get('litters')}x)...")
                    if kirim_aksi(act_url, headers, "slaughter", [kandang, hewan_id]):
                        ada_sembelih = True

        if not ada_sembelih:
            print("- Belum ada hewan yang mencapai batas beranak untuk disembelih.")

    except Exception as e:
        print("Terjadi kesalahan:", e)

if __name__ == "__main__":
    jalankan_bot()
