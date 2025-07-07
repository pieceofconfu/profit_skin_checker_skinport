import cloudscraper
import requests
from tkinter import *
from tkinter import ttk
from tkinter import messagebox
from colorama import Fore, Style, init
import gzip
import brotli
import zlib
import time
import threading

init(autoreset=True)

# Sabit ayarlar
SKINPORT_KOMISYON = 0.12
MIN_KAR_ORANI = 0.20  # %20
LIMIT = 500
SAYFA_SAYISI = 10  
DEFAULT_EUR_TRY = 45.0

def get_exchange_rate():
    try:
        eur_url = "https://api.frankfurter.app/latest?from=EUR&to=TRY"
        eur = requests.get(eur_url, timeout=5).json()["rates"]["TRY"]
        print(f"{Fore.GREEN}📈 EUR → TRY: {eur}")
        return float(eur)
    except Exception as e:
        print(f"{Fore.RED}❌ Kur alınamadı: {e}")
        print(f"{Fore.YELLOW}Varsayılan kur kullanılıyor: EUR→{DEFAULT_EUR_TRY}")
        return DEFAULT_EUR_TRY

def get_skinport_prices():

    def decompress_content(response):
        encoding = response.headers.get('Content-Encoding', '')
        print(f"DEBUG - Content-Encoding: {encoding}")  # Ekledik
        content = response.content
        try:
            if 'gzip' in encoding:
                return gzip.decompress(content).decode('utf-8')
            elif 'br' in encoding:
                return brotli.decompress(content).decode('utf-8')
            elif 'deflate' in encoding:
                return zlib.decompress(content).decode('utf-8')
            else:
                return content.decode('utf-8')
        except Exception as e:
            print(f"DEBUG - Decompress hata: {e}")
            return content.decode('utf-8', errors='ignore')

    url = "https://api.skinport.com/v1/items?currency=EUR"
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)",
        "Accept": "application/json, text/plain, */*",
        "Accept-Encoding": "gzip, deflate, br",
        "Accept-Language": "en-US,en;q=0.9",
        "Referer": "https://skinport.com/"
    }

    scraper = cloudscraper.create_scraper()
    import time

    retries = 3
    for attempt in range(retries):
        try:
            r = scraper.get(url, headers=headers, timeout=30)
            r.raise_for_status()
            content = decompress_content(r)
            print(f"DEBUG - Gelen içerik (ilk 1000 karakter):\n{content[:1000]}")
            items = json.loads(content)
            return {
                item["market_hash_name"]: float(item["min_price"])
                for item in items
                if item.get("min_price")
            }
        except Exception as e:
            print(f"{Fore.RED}Deneme {attempt+1} başarısız: {e}")
            time.sleep(3)

    print(f"{Fore.RED}❌ Skinport verisi alınamadı: Tüm denemeler başarısız.")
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
            json_data = r.json()
            items = json_data.get("data", {}).get("result", [])
            for item in items:
                name = item.get("product", {}).get("marketHashName")
                price = item.get("price")
                product_id = item.get("product", {}).get("id")
                product_url = f"https://www.bynogame.com/urun/{product_id}" if product_id else ""
                if name and isinstance(price, (int, float)):
                    all_items[name] = {
                        "price": price,
                        "url": product_url
                    }
            print(f"{Fore.CYAN}📄 ByNoGame Sayfa {page}: {len(items)} ürün")
        except Exception as e:
            print(f"{Fore.RED}❌ ByNoGame sayfa {page} verisi alınamadı: {e}")
    return all_items

def compare_prices(skinport, bynogame, eur_try, komisyon, min_kar_orani):
    sonuc = []

    for item in skinport:
        sp_fiyat_net = skinport[item] * eur_try * (1 - komisyon)

        if item not in bynogame:
            continue

        fiyat = bynogame[item]["price"]
        url = bynogame[item]["url"]

        kar = sp_fiyat_net - fiyat
        kar_orani = kar / fiyat if fiyat > 0 else 0

        if kar_orani >= min_kar_orani:
            sonuc.append({
                "skin": item,
                "alis": round(fiyat, 2),
                "link": url,
                "skinport_net": round(sp_fiyat_net, 2),
                "kar": round(kar, 2),
                "kar_orani": round(kar_orani * 100, 2)
            })

    return sorted(sonuc, key=lambda x: x["kar"], reverse=True)

# ---------- GUI Kısmı ----------

class App:
    def __init__(self, root):
        self.root = root
        self.root.title("CS2 Arbitraj Hesaplayıcı")
        self.root.geometry("1000x600")

        # Arama kutusu
        Label(root, text="Ürün Ara:").pack(anchor=W, padx=10, pady=5)
        self.search_var = StringVar()
        self.search_var.trace("w", self.update_filter)
        Entry(root, textvariable=self.search_var, width=40).pack(anchor=W, padx=10)

        # Tablo başlıkları
        columns = ("skin", "alis", "link", "skinport_net", "kar", "kar_orani")
        self.tree = ttk.Treeview(root, columns=columns, show="headings")
        for col in columns:
            self.tree.heading(col, text=col.capitalize(), command=lambda c=col: self.sort_by(c, False))
            self.tree.column(col, anchor=CENTER)
        self.tree.pack(fill=BOTH, expand=True, padx=10, pady=10)

        # Status bar
        self.status = Label(root, text="Hazır", relief=SUNKEN, anchor=W)
        self.status.pack(fill=X)

        # Verileri tut
        self.data = []

        # Başlat düğmesi
        self.btn_fetch = ttk.Button(root, text="Verileri Güncelle", command=self.start_fetch)
        self.btn_fetch.pack(pady=5)

    def start_fetch(self):
        self.btn_fetch.config(state=DISABLED)
        self.status.config(text="Veriler çekiliyor... Lütfen bekleyin.")
        threading.Thread(target=self.fetch_data).start()

    def fetch_data(self):
        try:
            eur_try = get_exchange_rate()
            skinport = get_skinport_prices()
            bynogame = get_bynogame_prices(LIMIT, SAYFA_SAYISI)
            self.data = compare_prices(skinport, bynogame, eur_try, SKINPORT_KOMISYON, MIN_KAR_ORANI)
            self.update_table()
            self.status.config(text=f"Veri güncellendi. Toplam {len(self.data)} ürün listelendi.")
        except Exception as e:
            messagebox.showerror("Hata", f"Veri çekme sırasında hata oluştu:\n{e}")
            self.status.config(text="Hata oluştu.")
        finally:
            self.btn_fetch.config(state=NORMAL)

    def update_table(self):
        # Tablodaki tüm satırları temizle
        for row in self.tree.get_children():
            self.tree.delete(row)

        # Filtreyi uygula ve ekle
        filter_text = self.search_var.get().lower()
        for item in self.data:
            if filter_text in item["skin"].lower():
                self.tree.insert("", "end", values=(
                    item["skin"],
                    item["alis"],
                    item["link"],
                    item["skinport_net"],
                    item["kar"],
                    item["kar_orani"]
                ))

    def update_filter(self, *args):
        self.update_table()

    def sort_by(self, col, descending):
        # Veriyi sırala
        self.data.sort(key=lambda x: x[col], reverse=descending)
        self.update_table()

        # Tersine sıralamayı toggle et
        self.tree.heading(col, command=lambda: self.sort_by(col, not descending))

def main():
    root = Tk()
    app = App(root)
    root.mainloop()

if __name__ == "__main__":
    main()
