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
        repairs = s.get("repairs", [])

        antre_repair = [r for r in repairs if r.get("state") == "waiting"]
        jumlah_repair = len(antre_repair)
        stok_batu = inv.get("fix_stone_1", 0)

        print(f"Antrean Perbaikan Bengkel (waiting): {jumlah_repair} item")
        print("Detail Repair:", antre_repair)
        print(f"Stok fix_stone_1 di gudang saat ini: {stok_batu}")

        # Sementara hitung 5 batu per item perbaikan (bisa disesuaikan setelah lihat Detail Repair)
        butuh_batu = jumlah_repair * 5
        kekurangan = butuh_batu - stok_batu

        print("\n=== PROSES BELI KHUSUS PERBAIKAN BENGKEL ===")
        if kekurangan <= 0:
            print(f"- Stok batu perbaikan cukup ({stok_batu}/{butuh_batu}). Tidak perlu beli.")
            return

        gate_urut = sorted(gate, key=lambda x: x.get("price", 999999))
        ada_pembelian = False

        for tawaran in gate_urut:
            if tawaran.get("item") == "fix_stone_1" and tawaran.get("n", 0) > 0:
                tawaran_id = tawaran.get("id")
                qty_tersedia = tawaran.get("n", 0)
                harga = tawaran.get("price", 0)

                beli_qty = min(qty_tersedia, kekurangan)
                print(f"- Kurang {kekurangan}x fix_stone_1. Membeli {beli_qty}x (@ {harga} SH)...")
                if kirim_aksi(act_url, headers, "gateBuy", [tawaran_id, beli_qty]):
                    kekurangan -= beli_qty
                    ada_pembelian = True

                if kekurangan <= 0:
                    break

        if not ada_pembelian:
            print("- Tidak ada tawaran fix_stone_1 yang tersedia di Gerbang saat ini.")

    except Exception as e:
        print("Terjadi kesalahan:", e)

if __name__ == "__main__":
    jalankan_bot()
