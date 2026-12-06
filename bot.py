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

        # 1. Hitung kebutuhan langsung dari Pahlawan (wantMats)
        target_stok = {}
        for h in heroes:
            for item, jumlah in h.get("wantMats", {}).items():
                target_stok[item] = target_stok.get(item, 0) + jumlah

        # 2. Tambah kebutuhan bahan untuk antrean Perbaikan Bengkel yang masih 'waiting'
        antre_repair = [r for r in repairs if r.get("state") == "waiting"]
        jumlah_repair = len(antre_repair)
        if jumlah_repair > 0:
            target_stok["fix_stone_1"] = target_stok.get("fix_stone_1", 0) + (jumlah_repair * 5)
            target_stok["bone"] = max(target_stok.get("bone", 0), 15)
            target_stok["thin_hide"] = max(target_stok.get("thin_hide", 0), 15)
            target_stok["rough_hide"] = max(target_stok.get("rough_hide", 0), 15)

        print(f"Antrean Perbaikan Bengkel: {jumlah_repair} item")
        print("Target Minimum Stok Gudang:", target_stok)

        # 3. Urutkan tawaran di Gerbang dari harga termurah
        gate_urut = sorted(gate, key=lambda x: x.get("price", 999999))

        print("\n=== PROSES BELI OTOMATIS DI GERBANG ===")
        ada_pembelian = False
        for tawaran in gate_urut:
            item = tawaran.get("item")
            tawaran_id = tawaran.get("id")
            qty_tersedia = tawaran.get("n", 0)
            harga = tawaran.get("price", 0)

            if item in target_stok and qty_tersedia > 0:
                stok_sekarang = inv.get(item, 0)
                kekurangan = target_stok[item] - stok_sekarang

                if kekurangan > 0:
                    beli_qty = min(qty_tersedia, kekurangan)
                    print(f"- Kurang {kekurangan}x {item}. Membeli {beli_qty}x (@ {harga} SH)...")
                    if kirim_aksi(act_url, headers, "gateBuy", [tawaran_id, beli_qty]):
                        inv[item] = stok_sekarang + beli_qty
                        ada_pembelian = True

        if not ada_pembelian:
            print("- Semua kebutuhan pahlawan dan bahan bengkel sudah terpenuhi / belum ada di Gerbang.")

    except Exception as e:
        print("Terjadi kesalahan:", e)

if __name__ == "__main__":
    jalankan_bot()
    
