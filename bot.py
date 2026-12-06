import os
import requests

TARGET_URL = os.getenv("TARGET_URL")
TOKEN_GAME = os.getenv("TOKEN_GAME")

def jalankan_bot():
    if not TARGET_URL or not TOKEN_GAME:
        print("Error: TARGET_URL atau TOKEN_GAME belum diisi di GitHub Secrets!")
        return

    headers = {
        "accept": "*/*",
        "authorization": TOKEN_GAME,
        "user-agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
    }

    print("Menghubungkan ke server...")
    try:
        response = requests.get(TARGET_URL, headers=headers, timeout=15)
        print("Status Kode:", response.status_code)
        data = response.json()
        s = data.get("s", {})
        for kunci in ["gate", "heroes", "quests", "queues", "board", "demand", "market"]:
            print(f"=== {kunci.upper()} ===")
            print(s.get(kunci))
    except Exception as e:
        print("Terjadi kesalahan koneksi:", e)

if __name__ == "__main__":
    jalankan_bot()
    
