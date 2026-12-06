import os
import requests

TARGET_URL = os.getenv("TARGET_URL")
TOKEN_GAME = os.getenv("TOKEN_GAME")

def kirim_aksi(act_url, headers, nama_aksi, args):
    payload = {"name": nama_aksi, "args": args}
    try:
        res = requests.post(act_url, headers=headers, json=payload, timeout=15)
        hasil = res.json()
        ok = hasil.get("result", {}).get("ok", False)
        print(f"  -> Beli ID {args[0]} ({args[1]}x): {'BERHASIL' if ok else 'GAGAL'} | Status {res.status_code}")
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
        heroes = s.get("heroes", [])
        repairs = s.get("repairs", [])

        total_dibutuhkan = {}

        # 1. Hitung bahan yang diminta pahlawan saat ini
        for h in heroes:
            for item, jumlah in h.get("wantMats", {}).items():
                total_dibutuhkan[item] = total_dibutuhkan.get(item, 0) + jumlah

        # 2. Hitung batu perbaikan khusus untuk antrean bengkel yang tertahan ('waiting')
        antre_repair = [r for r in repairs if r.get("state") == "waiting"]
        jumlah_repair = len(antre_repair)
        if jumlah_repair > 0:
            # 1 item perbaikan = 1 fix_stone_1 (ubah angka 1 jika butuh lebih)
            total_dibutuhkan["fix_stone_1"] = total_dibutuhkan.get("fix_stone_1", 0) + (jumlah_repair * 1)

        print(f"Antrean Perbaikan Bengkel (waiting): {jumlah_repair} item")
        print("Total Kebutuhan Saat Ini:", total_dibutuhkan)

        gate_urut = sorted(gate, key=lambda x: x.get("price", 999999))

        print("\n=== PROSES BELI SESUAI KEBUTUHAN ===")
        ada_pembelian = False
        for tawaran in gate_urut:
            item = tawaran.get("item")
            tawaran_id = tawaran.get("id")
            qty_tersedia = tawaran.get("n", 0)
            harga = tawaran.get("price", 0)

            if item in total_dibutuhkan and qty_tersedia > 0:
                stok_gudang = inv.get(item, 0)
                kekurangan = total_dibutuhkan[item] - stok_gudang

                if kekurangan > 0:
                    beli_qty = min(qty_tersedia, kekurangan)
                    print(f"- Butuh {total_dibutuhkan[item]}x {item} (Stok: {stok_gudang}, Kurang: {kekurangan}x). Membeli {beli_qty}x (@ {harga} SH)...")
                    if kirim_aksi(act_url, headers, "gateBuy", [tawaran_id, beli_qty]):
                        inv[item] = stok_gudang + beli_qty
                        ada_pembelian = True

        if not ada_pembelian:
            print("- Tidak ada kekurangan bahan saat ini.")

    except Exception as e:
        print("Terjadi kesalahan:", e)

if __name__ == "__main__":
    jalankan_bot()
