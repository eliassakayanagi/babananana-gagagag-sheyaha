import os
import requests

TARGET_URL = os.getenv("TARGET_URL")
TOKEN_GAME = os.getenv("TOKEN_GAME")

def jalankan_bot():
    if not TARGET_URL or not TOKEN_GAME:
        print("Error: TARGET_URL atau TOKEN_GAME belum diisi!")
        return

    headers = {
        "accept": "*/*",
        "authorization": TOKEN_GAME,
        "user-agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
    }

    try:
        response = requests.get(TARGET_URL, headers=headers, timeout=15)
        data = response.json()
        s = data.get("s", {})
        inv = s.get("inv", {})
        gate = s.get("gate", [])
        heroes = s.get("heroes", [])

        print("=== LAPORAN KEBUTUHAN PAHLAWAN ===")
        kebutuhan_total = {}
        for h in heroes:
            nama = h.get("name", "Pahlawan")
            want = h.get("wantMats", {})
            print(f"- {nama} butuh: {want}")
            for item, jumlah in want.items():
                kebutuhan_total[item] = kebutuhan_total.get(item, 0) + jumlah

        print("\n=== CEK TAWARAN DI GERBANG (GATE) ===")
        for tawaran in gate:
            item = tawaran.get("item")
            qty = tawaran.get("n")
            harga = tawaran.get("price")
            stok_gudang = inv.get(item, 0)
            
            # Tandai jika barang ini sedang dicari pahlawan
            status = " [DICARI PAHLAWAN!]" if item in kebutuhan_total else ""
            print(f"- {item}: {qty} pcs @ {harga} SH (Stok gudang: {stok_gudang}){status}")

    except Exception as e:
        print("Terjadi kesalahan:", e)

if __name__ == "__main__":
    jalankan_bot()
