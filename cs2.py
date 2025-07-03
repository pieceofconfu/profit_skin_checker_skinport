import cloudscraper
import requests
from tabulate import tabulate
from colorama import Fore, Style, init

init(autoreset=True)

# Sabit ayarlar
SKINPORT_KOMISYON = 0.12
MIN_KAR_ORANI = 0.20  # %20
LIMIT = 500
SAYFA_SAYISI = 42
DEFAULT_EUR_TRY = 45.0

def get_euro_exchange_rate():
    url = "https://api.exchangerate.host/latest?base=EUR&symbols=TRY"
    try:
        r = requests.get(url, timeout=5)
        r.raise_for_status()
        data = r.json()
        kur = data["rates"]["TRY"]
        print(f"{Fore.GREEN}📈 Güncel EUR → TRY kuru: {kur}")
        return kur
    except Exception as e:
        print(f"{Fore.RED}❌ Kuru alırken hata oluştu: {e}")
        print(f"{Fore.YELLOW}Varsayılan kuru kullanılıyor: {DEFAULT_EUR_TRY}")
        return DEFAULT_EUR_TRY

def get_skinport_prices():
    url = "https://api.skinport.com/v1/items?currency=EUR"
    try:
        r = requests.get(url, timeout=15)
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
            r = scraper.get(url, headers=headers, timeout=15)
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

    # Alış fiyatına göre yüksekten düşüğe sıralama
    return sorted(sonuc, key=lambda x: x[1], reverse=True)

def main():
    print(f"{Fore.GREEN}=== CS2 Skin Kar Marjı Hesaplayıcı ==={Style.RESET_ALL}")

    kur = get_euro_exchange_rate()

    print(f"\n{Fore.MAGENTA}🔄 Veriler çekiliyor...\n")

    skinport = get_skinport_prices()
    bynogame = get_bynogame_prices(LIMIT, SAYFA_SAYISI)

    print(f"\n{Fore.GREEN}✅ Skinport'tan gelen ürün sayısı: {len(skinport)}")
    print(f"✅ ByNoGame'den gelen ürün sayısı: {len(bynogame)}\n")

    print(f"{Fore.MAGENTA}📊 Kârlı ürünler listeleniyor (Min kâr: %{MIN_KAR_ORANI * 100:.0f})...\n")

    sonuc = compare_prices(skinport, bynogame, kur, SKINPORT_KOMISYON, MIN_KAR_ORANI)

    if not sonuc:
        print(f"{Fore.RED}❌ Kârlı skin bulunamadı.")
        return

    tablo = tabulate(sonuc, headers=["Skin", "Alış (TRY)", "Satış Net (TRY)", "Kâr", "Kâr %"], tablefmt="fancy_grid")
    print(tablo)

if __name__ == "__main__":
    main()

