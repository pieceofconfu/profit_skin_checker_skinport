import cloudscraper
import requests
from tabulate import tabulate
from colorama import Fore, Style, init

# colorama'yı başlat (Windows için renk desteği)
init(autoreset=True)

def input_float(prompt, default):
    try:
        val = input(f"{prompt} [{default}]: ").strip()
        return float(val) if val else default
    except:
        print("⚠️ Geçersiz sayı girdiniz, varsayılan kullanılacak.")
        return default

def input_int(prompt, default):
    try:
        val = input(f"{prompt} [{default}]: ").strip()
        return int(val) if val else default
    except:
        print("⚠️ Geçersiz sayı girdiniz, varsayılan kullanılacak.")
        return default

# 🔧 Ayarlar varsayılanları
KUR_DEFAULT = 35.0  # EUR → TRY kuru
SKINPORT_KOMISYON_DEFAULT = 0.12
MIN_KAR_ORANI_DEFAULT = 0.10  # %10
LIMIT_DEFAULT = 100
SAYFA_SAYISI_DEFAULT = 10

# 🌍 Skinport fiyatlarını çeker (EUR)
def get_skinport_prices():
    url = "https://api.skinport.com/v1/items?currency=EUR"
    try:
        r = requests.get(url, timeout=10)
        r.raise_for_status()
        items = r.json()
        return {
            item["market_hash_name"]: float(item["min_price"])
            for item in items
            if item.get("min_price")
        }
    except Exception as e:
        print(f"{Fore.RED}❌ Skinport verisi alınamadı: {e}")
        return {}

# 🌍 ByNoGame fiyatlarını çeker (Cloudflare destekli)
def get_bynogame_prices(limit, sayfa_sayisi):
    all_items = {}
    headers = {
        "User-Agent": "Mozilla/5.0",
        "Accept": "application/json"
    }
    scraper = cloudscraper.create_scraper()

    for page in range(1, sayfa_sayisi + 1):
        url = f"https://gw.bynogame.com/steam-listings/v2/listings?limit={limit}&page={page}&sort=Id:-1"
        try:
            r = scraper.get(url, headers=headers, timeout=10)
            r.raise_for_status()
            try:
                json_data = r.json()
            except Exception as e:
                print(f"{Fore.YELLOW}⚠️ JSON ayrıştırılamadı (sayfa {page}): {e}")
                print("Yanıt:", r.text[:200], "...")
                continue

            items = json_data.get("data", {}).get("result", [])
            for item in items:
                name = item.get("product", {}).get("marketHashName")
                price = item.get("price")
                if name and isinstance(price, (int, float)):
                    all_items[name] = price
            print(f"{Fore.CYAN}Sayfa {page} - Ürün sayısı: {len(items)}")
        except Exception as e:
            print(f"{Fore.RED}❌ ByNoGame sayfa {page} verisi alınamadı: {e}")
    return all_items

# 📊 Karşılaştırma işlemi
def compare_prices(skinport, bynogame, kur, komisyon, min_kar_orani):
    sonuc = []

    for item in bynogame:
        if item in skinport:
            alis = bynogame[item]
            satis_gross = skinport[item] * kur
            satis_net = satis_gross * (1 - komisyon)
            kar = satis_net - alis
            kar_orani = kar / alis if alis > 0 else 0

            if kar_orani >= min_kar_orani:
                sonuc.append((item, round(alis, 2), round(satis_net, 2), round(kar, 2), round(kar_orani * 100, 2)))

    return sorted(sonuc, key=lambda x: x[3], reverse=True)

def main():
    print(f"{Fore.GREEN}=== CS2 Skin Kar Marjı Hesaplayıcı ==={Style.RESET_ALL}")

    kur = input_float("EUR → TRY kuru giriniz", KUR_DEFAULT)
    komisyon = input_float("Skinport komisyon oranı (örn: 0.12)", SKINPORT_KOMISYON_DEFAULT)
    min_kar = input_float("Minimum kâr oranı (%)", MIN_KAR_ORANI_DEFAULT * 100) / 100
    limit = input_int("ByNoGame API sayfa başı ürün limiti", LIMIT_DEFAULT)
    sayfa_sayisi = input_int("Kaç sayfa çekilsin?", SAYFA_SAYISI_DEFAULT)

    print("\n🔄 Veriler çekiliyor...\n")

    skinport = get_skinport_prices()
    bynogame = get_bynogame_prices(limit, sayfa_sayisi)

    print(f"\n{Fore.GREEN}✅ Skinport'tan gelen ürün sayısı: {len(skinport)}")
    print(f"✅ ByNoGame'den gelen ürün sayısı: {len(bynogame)}\n")

    print(f"{Fore.MAGENTA}📊 Kârlı ürünler listeleniyor (Min kâr: %{min_kar * 100:.1f})...\n")

    sonuc = compare_prices(skinport, bynogame, kur, komisyon, min_kar)

    if not sonuc:
        print(f"{Fore.RED}❌ Kârlı skin bulunamadı.")
        return

    tablo = tabulate(sonuc, headers=["Skin", "Alış (TRY)", "Satış Net (TRY)", "Kâr", "Kâr %"], tablefmt="fancy_grid")
    print(tablo)

if __name__ == "__main__":
    main()
