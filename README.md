# 🎯 CS2 Arbitrage Calculator

A powerful desktop GUI tool built with Python and Tkinter that compares **Skinport** and **ByNoGame** item prices in real-time, helping users spot high-profit opportunities in the CS2 (CS:GO) skin market.

---

## 🧠 Features

- 🔄 Live price fetching from **Skinport** and **ByNoGame**
- 💰 Calculates net profit after Skinport commission and exchange rate
- 📊 Displays items with minimum profit margin (default: 20%)
- 🔍 Search and filter items instantly
- 🔃 Sortable table by profit, price, or name
- 🇹🇷 EUR → TRY exchange rate pulled live (fallback available)
- ⚡ Multithreaded data fetching for better performance

---

## 🖥️ Screenshots
![Screenshot from 2025-07-08 10-30-58](https://github.com/user-attachments/assets/48d717e5-7f81-4603-b285-cad6a8aad698)
![Screenshot from 2025-07-08 10-31-44](https://github.com/user-attachments/assets/02a579de-4904-48e8-832d-da577952ca23)

---

## 🚀 How It Works

1. Retrieves item prices in EUR from **Skinport API**
2. Retrieves item prices in TRY from **ByNoGame**
3. Applies EUR → TRY exchange rate
4. Calculates net price after Skinport commission
5. Compares prices and highlights profitable items

---

## ⚙️ Requirements

- Python 3.7+
- Modules:
  - `requests`
  - `cloudscraper`
  - `tkinter` (built-in)
  - `colorama`

Install dependencies:
```bash
pip install requests cloudscraper colorama
