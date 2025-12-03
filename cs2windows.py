import httpx
import cloudscraper
import webbrowser
from tkinter import *
from tkinter import ttk
from tkinter import messagebox
from colorama import Fore, init
import threading
import time

init(autoreset=True)

# Sabit ayarlar
SKINPORT_KOMISYON = 0.05  # KOMİSYON %5
DEFAULT_KAR_ORANI = 0.20
LIMIT = 500
SAYFA_SAYISI = 10
DEFAULT_EUR_TRY = 45.0

CURRENCY_RATES = {
    "EUR": 1.0,
    "TRY": DEFAULT_EUR_TRY,
    "USD": 1.1
}

# Kabul edilen kategori isimleri
ACCEPTED_CATEGORIES = ["Weapon", "Sticker"]

def format_number(num):
    """Sayıları binlik ayracı ile biçimlendirir."""
    return "{:,.0f}".format(round(num)).replace(",", ".")

def format_percent(num):
    """Yüzdeyi iki ondalık basamakla biçimlendirir."""
    return "{:.2f}".format(num).replace(".", ",") + " %"

def get_exchange_rate(base_currency):
    """Güncel EUR döviz kurunu çeker."""
    if base_currency == "EUR":
        return 1.0
    try:
        url = f"https://api.frankfurter.app/latest?from=EUR&to={base_currency}"
        rate = httpx.get(url, timeout=5).json()["rates"][base_currency]
        print(f"{Fore.GREEN}📈 EUR → {base_currency}: {rate}")
        return float(rate)
    except Exception as e:
        print(f"{Fore.RED}❌ Kur alınamadı: {e}")
        print(f"{Fore.YELLOW}Varsayılan kur kullanılıyor: EUR→{CURRENCY_RATES[base_currency]}")
        return CURRENCY_RATES[base_currency]

def get_skinport_prices():
    """Skinport API'sinden en düşük fiyat ve likidite verilerini çeker."""
    url = "https://api.skinport.com/v1/items?currency=EUR"
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)",
        "Accept": "application/json",
        "Accept-Encoding": "br, gzip, deflate",
        "Accept-Language": "en-US,en;q=0.9"
    }
    for attempt in range(3):
        try:
            with httpx.Client(headers=headers, timeout=30) as client:
                response = client.get(url)
                response.raise_for_status()
                items = response.json()
                
                # Sadece Silah ve Stickerları filtrele
                filtered_items = [
                    item for item in items 
                    if item.get("min_price") and item.get("category") in ACCEPTED_CATEGORIES
                ]
                
                return {
                    item["market_hash_name"]: {
                        "min_price": float(item["min_price"]),
                        "quantity": int(item.get("quantity", 0)) 
                    }
                    for item in filtered_items
                }
        except Exception as e:
            print(f"{Fore.RED}❌ Skinport verisi Deneme {attempt+1} başarısız: {e}")
            if attempt < 2:
                time.sleep(5)
            else:
                print(f"{Fore.RED}❌ Skinport verisi alınamadı, tüm denemeler başarısız.")
                if 'response' in locals():
                    print(f"{Fore.YELLOW}Gelen cevap (ilk 1000 karakter):\n{response.text[:1000]}")
                return {}

def get_bynogame_prices(limit, sayfa_sayisi):
    """ByNoGame API'sinden liste fiyatlarını çeker ve filtreler."""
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
                product_info = item.get("product", {})
                name = product_info.get("marketHashName")
                price = item.get("price")
                product_id = product_info.get("id")
                slug = product_info.get("slug", "").strip()
                category_name = product_info.get("categoryName") # Kategori adı çekiliyor
                
                # FİLTRELEME: Sadece kabul edilen kategorileri al
                if category_name not in ACCEPTED_CATEGORIES:
                    continue
                
                product_url = f"https://www.bynogame.com/en/games/cs2-skin/{slug}-p{product_id}" if product_id and slug else "" 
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
    """Skinport ve ByNoGame fiyatlarını karşılaştırır."""
    sonuc = []
    for item in skinport:
        # Skinport Net Satış Fiyatı (EUR * Kur * (1 - %5 Komisyon))
        sp_fiyat_net = skinport[item]["min_price"] * eur_try * (1 - komisyon)
        likidite = skinport[item]["quantity"]

        if item not in bynogame:
            continue
            
        fiyat = bynogame[item]["price"] # ByNoGame Alış Fiyatı
        url = bynogame[item]["url"]
        
        # Kâr ve Kâr Oranı Hesaplama
        kar = sp_fiyat_net - fiyat
        kar_orani = kar / fiyat if fiyat > 0 else 0
        
        # Minimum kar oranını geçen ürünleri listeye ekle
        if kar_orani >= min_kar_orani:
            sonuc.append({
                "skin": item,
                "alis": fiyat,
                "link": url,
                "skinport_net": sp_fiyat_net,
                "kar": kar,
                "kar_orani": kar_orani * 100,
                "likidite": likidite
            })
            
    # Likiditeye göre (en yüksek miktar en başta) sıralama
    return sorted(sonuc, key=lambda x: x["likidite"], reverse=True)

class App:
    def __init__(self, root):
        self.root = root
        self.root.title("CS2 Arbitraj Hesaplayıcı")
        self.root.geometry("1150x650")

        self.currency_var = StringVar(value="TRY")
        self.kar_orani_var = DoubleVar(value=DEFAULT_KAR_ORANI * 100)

        # Arayüz Öğeleri
        Label(root, text="Minimum Kar Oranı (%):").pack(anchor=W, padx=10)
        Spinbox(root, from_=0, to=100, increment=1, textvariable=self.kar_orani_var, width=10).pack(anchor=W, padx=10)

        Label(root, text="Para Birimi:").pack(anchor=W, padx=10)
        OptionMenu(root, self.currency_var, "TRY", "EUR", "USD").pack(anchor=W, padx=10)

        Label(root, text="Ürün Ara:").pack(anchor=W, padx=10)
        self.search_var = StringVar()
        self.search_var.trace("w", self.update_filter)
        Entry(root, textvariable=self.search_var, width=40).pack(anchor=W, padx=10)

        # Tablo Oluşturma
        columns = ("skin", "alis", "link", "skinport_net", "kar", "kar_orani", "likidite")
        self.tree = ttk.Treeview(root, columns=columns, show="headings")
        for col in columns:
            self.tree.heading(col, text=col.capitalize(), command=lambda c=col: self.sort_by(c, False))
            if col == "likidite":
                 self.tree.column(col, anchor=CENTER, width=100)
            else:
                self.tree.column(col, anchor=CENTER)

        self.tree.pack(fill=BOTH, expand=True, padx=10, pady=10)
        self.tree.bind("<Double-1>", self.open_link)

        # Durum Çubuğu ve Güncelle Butonu
        self.status = Label(root, text="Hazır", relief=SUNKEN, anchor=W)
        self.status.pack(fill=X)

        self.data = []
        self.btn_fetch = ttk.Button(root, text="Verileri Güncelle", command=self.start_fetch)
        self.btn_fetch.pack(pady=5)

    def start_fetch(self):
        """Veri çekme işlemini ayrı bir thread'de başlatır."""
        self.btn_fetch.config(state=DISABLED)
        self.status.config(text="Veriler çekiliyor... Lütfen bekleyin.")
        threading.Thread(target=self.fetch_data).start()

    def fetch_data(self):
        """Skinport ve ByNoGame verilerini çeker ve karşılaştırır."""
        try:
            selected_currency = self.currency_var.get()
            eur_rate = get_exchange_rate(selected_currency)
            komisyon = SKINPORT_KOMISYON
            kar_orani = self.kar_orani_var.get() / 100.0
            
            self.status.config(text="Skinport verileri çekiliyor...")
            skinport = get_skinport_prices()
            
            self.status.config(text="ByNoGame verileri çekiliyor...")
            bynogame = get_bynogame_prices(LIMIT, SAYFA_SAYISI)
            
            self.status.config(text="Veriler karşılaştırılıyor...")
            self.data = compare_prices(skinport, bynogame, eur_rate, komisyon, kar_orani)
            
            self.root.after(0, self.update_table)
            self.status.config(text=f"Veri güncellendi. Toplam {len(self.data)} ürün listelendi.")
            
        except Exception as e:
            messagebox.showerror("Hata", f"Veri çekme sırasında hata oluştu:\n{e}")
            self.status.config(text="Hata oluştu.")
        finally:
            self.btn_fetch.config(state=NORMAL)

    def update_table(self):
        """Tabloyu güncel veri ve filtrelerle doldurur."""
        for row in self.tree.get_children():
            self.tree.delete(row)
            
        filter_text = self.search_var.get().lower()
        
        for item in self.data:
            if filter_text in item["skin"].lower():
                tags = ()
                if item["kar_orani"] >= 25:
                    tags = ("high",)
                elif item["kar_orani"] >= 10:
                    tags = ("mid",)
                    
                self.tree.insert("", "end", values=(
                    item["skin"],
                    format_number(item["alis"]),
                    item["link"],
                    format_number(item["skinport_net"]),
                    format_number(item["kar"]),
                    format_percent(item["kar_orani"]),
                    format_number(item["likidite"])
                ), tags=tags)
                
        self.tree.tag_configure("high", background="#d0f0c0")
        self.tree.tag_configure("mid", background="#fffacd")

    def update_filter(self, *args):
        """Arama kutusuna yazıldıkça tabloyu yeniden filtreler."""
        self.update_table()

    def sort_by(self, col, descending):
        """Tablo sütun başlığına tıklandığında veriyi sıralar."""
        
        def convert_value(item):
            value = item[col]
            if col in ["alis", "skinport_net", "kar", "kar_orani", "likidite"]:
                # Sayısal değerleri doğru sıralamak için int/float'a çevirme.
                # format_percent ve format_number'ın oluşturduğu biçimi temizler.
                try:
                    # Virgülleri sil, yüzdeyi sil ve float'a çevir
                    return float(str(value).replace(".", "").replace(",", ".").replace(" %", ""))
                except ValueError:
                    return 0.0 # Çevrilemezse sıfır kabul et
            return value

        self.data.sort(key=convert_value, reverse=descending)
        self.update_table()
        self.tree.heading(col, command=lambda: self.sort_by(col, not descending))

    def open_link(self, event):
        """Çift tıklanan ürünün ByNoGame linkini tarayıcıda açar."""
        selected = self.tree.selection()
        if selected:
            item = self.tree.item(selected[0])["values"]
            url = item[2] 
            if url:
                webbrowser.open(url)
            else:
                messagebox.showinfo("Bilgi", "Bu ürün için geçerli bir ByNoGame linki bulunamadı.")

def main():
    root = Tk()
    app = App(root)
    root.mainloop()

if __name__ == "__main__":
    main()