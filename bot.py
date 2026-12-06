import os
import requests

TARGET_URL = os.getenv("TARGET_URL")
TOKEN_GAME = os.getenv("TOKEN_GAME")

def kirim_aksi(act_url, headers, nama_aksi, args):
    payload = {"name": nama_aksi, "args": args}
    try:
        res = requests.post(act_url, headers=headers, json=payload, timeout=15)
        print(f"  -> Hasil aksi {nama_aksi} {args}: Status {res.status_code} | {res.text[:150]}")
    except Exception as e:
        print(f"  -> Gagal kirim aksi {nama_aksi}: {e}")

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

        kebutuhan_total = {}
        for h in heroes:
            for item, jumlah in h.get("wantMats", {}).items():
                kebutuhan_total[item] = kebutuhan_total.get(item, 0) + jumlah

        print("Kebutuhan Pahlawan:", kebutuhan_total)

        print("\n=== CEK & BELI DI GERBANG ===")
        for tawaran in gate:
            item = tawaran.get("item")
            tawaran_id = tawaran.get("id")
            qty_tersedia = tawaran.get("n", 0)
            harga = tawaran.get("price", 0)
            stok_sekarang = inv.get(item, 0)

            if item in kebutuhan_total and qty_tersedia > 0:
                target_butuh = kebutuhan_total[item]
                kekurangan = target_butuh - stok_sekarang

                if kekurangan > 0:
                    beli_qty = min(qty_tersedia, kekurangan)
                    print(f"- Membeli {beli_qty}x {item} (@ {harga} SH) dari ID {tawaran_id}...")
                    kirim_aksi(act_url, headers, "gateBuy", [tawaran_id, beli_qty])
                else:
                    print(f"- {item} sudah cukup di gudang ({stok_sekarang}/{target_butuh}).")

        print("\n=== DATA BENGKEL SAAT INI ===")
        print("Antrean Buat (queues.shop):", s.get("queues", {}).get("shop"))
        print("Perbaikan (repairs):", s.get("repairs"))
        print("Rak Display (shelves):", s.get("shelves"))

    except Exception as e:
        print("Terjadi kesalahan:", e)

if __name__ == "__main__":
    jalankan_bot()
