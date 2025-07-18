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
<img width="1920" height="1080" alt="Screenshot from 2025-07-18 14-15-07" src="https://github.com/user-attachments/assets/85ed411a-d8fc-4d9b-bbcd-d00e38a3683b" />
<img width="1920" height="1080" alt="Screenshot from 2025-07-18 14-15-26" src="https://github.com/user-attachments/assets/d5bf22a7-7e64-4608-a7ca-444ca9b2a560" />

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
