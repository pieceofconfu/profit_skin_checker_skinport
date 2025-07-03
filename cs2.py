import requests
import tkinter as tk
from tkinter import ttk

# API endpointler
BYNOGAME_API = "https://gw.bynogame.com/steam-listings/v2/listings?limit=50&page=1&sort=Id:-1&filters=AppId:730%3BOnlyInStock:true%3BDisplayInNewListings:true"
SKINPORT_API = "https://api.skinport.com/v1/items?app_id=730"

def get_bynogame_prices():
    print("ByNoGame verisi çekiliyor...")
    headers = {"User-Agent": "Mozilla/5.0"}
    r = requests.get(BYNOGAME_API, headers=headers)
    result = {}
    if r.status_code != 200:
        print(f"ByNoGame HTTP Hatası: {r.status_code}")
        return result
    data = r.json()
    for item in data.get("Items", []):
        name = item.get("MarketHashName", "").lower()
        price = item.get("Price", 0) / 100  # kuruş -> TL
        if name and price > 0:
            result[name] = price
            print(f"ByNoGame: {name} - {price} TL")
    print(f"Toplam ByNoGame ürün: {len(result)}")
    return result

def get_skinport_prices():
    print("Skinport verisi çekiliyor...")
    headers = {"User-Agent": "Mozilla/5.0"}
    r = requests.get(SKINPORT_API, headers=headers)
    result = {}
    if r.status_code != 200:
        print(f"Skinport HTTP Hatası: {r.status_code}")
        return result
    try:
        items = r.json()
        for item in items:
            name = item.get("market_hash_name", "").lower()
            price = item.get("min_price")
            if name and price:
                result[name] = float(price)
                print(f"Skinport: {name} - {price} EUR")
    except Exception as e:
        print("Skinport JSON Hatası:", e)
    print(f"Toplam Skinport ürün: {len(result)}")
    return result

def get_euro_to_try():
    try:
        r = requests.get("https://api.exchangerate.host/latest?base=EUR&symbols=TRY")
        data = r.json()
        rate = float(data["rates"]["TRY"])
        print(f"Döviz kuru EUR->TRY: {rate}")
        return rate
    except:
        print("Döviz kuru alınamadı, varsayılan 35 kullanılıyor.")
        return 35.0

def calculate_profits():
    euro_to_try = get_euro_to_try()
    b_prices = get_bynogame_prices()
    s_prices = get_skinport_prices()
    results = []

    # ByNoGame'deki her ürünü Skinport'ta ara (esnek isim karşılaştırma)
    for b_name, b_price in b_prices.items():
        matched_skins = {s_name: s_price for s_name, s_price in s_prices.items() if b_name in s_name or s_name in b_name}
        if matched_skins:
            min_price_eur = min(matched_skins.values())
            sell_price_try = min_price_eur * euro_to_try
            net_sell = sell_price_try * 0.88  # %12 komisyon
            profit = net_sell - b_price
            margin = (profit / b_price) * 100 if b_price else 0
            if margin >= 15:
                results.append((
                    b_name.title(),
                    round(b_price, 2),
                    round(sell_price_try, 2),
                    round(net_sell, 2),
                    round(profit, 2),
                    round(margin, 2)
                ))

    # Kâr marjına göre büyükten küçüğe sırala
    results.sort(key=lambda x: x[5], reverse=True)
    return results

def show_results():
    for row in tree.get_children():
        tree.delete(row)
    rows = calculate_profits()
    for row in rows:
        tree.insert("", "end", values=row)

# Tkinter GUI ayarları
root = tk.Tk()
root.title("ByNoGame - Skinport Kar Marjı Analizi")

cols = ("Skin", "ByNoGame Fiyatı (TL)", "Skinport Fiyatı (TL)", "Net Gelir", "Kâr", "% Marj")
tree = ttk.Treeview(root, columns=cols, show="headings")
for col in cols:
    tree.heading(col, text=col)
    tree.column(col, width=150)
tree.pack(fill="both", expand=True)

btn = tk.Button(root, text="Güncel Verileri Getir", command=show_results)
btn.pack(pady=10)

root.mainloop()
