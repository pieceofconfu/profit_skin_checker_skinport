# profit_skin_checker_skinport

A Python **Tkinter** desktop arbitrage calculator comparing live **Skinport** and **ByNoGame** CS2 (CS:GO) skin prices with real-time EUR exchange-rate conversion, commission deduction, liquidity sorting, and a pre-built Windows executable.

---

## Features

- **Live Dual-Market Fetching:** Pulls minimum EUR prices and stock quantity (`quantity`) from the **Skinport API** (`https://api.skinport.com/v1/items?currency=EUR`) and paginated TRY listings from **ByNoGame** (`https://gw.bynogame.com/steam-listings/v2/listings` via `cloudscraper`).
- **Live Currency Conversion:** Fetches current `EUR → TRY / USD / EUR` rates from Frankfurter (`https://api.frankfurter.app/latest`) with configurable fallback defaults.
- **Net Profit & Liquidity Analysis:** Computes net Skinport payout after commission (`5%` in `cs2windows.py`, `12%` in `cs2.py`/`cs2ex.py`), filters by a configurable minimum profit margin (default `20%`), and sorts by Skinport market liquidity.
- **Interactive Desktop UI:** Background-threaded fetching, instant skin search, clickable multi-column sorting, color-coded profit tiers (`>= 25%` green, `>= 10%` yellow), and double-click row opening to the ByNoGame listing URL.

---

## Screenshots

<img width="1920" height="1080" alt="CS2 Arbitrage Calculator Screenshot 1" src="https://github.com/user-attachments/assets/85ed411a-d8fc-4d9b-bbcd-d00e38a3683b" />
<img width="1920" height="1080" alt="CS2 Arbitrage Calculator Screenshot 2" src="https://github.com/user-attachments/assets/d5bf22a7-7e64-4608-a7ca-444ca9b2a560" />

---

## Repository Structure

| File | Responsibility |
| :--- | :--- |
| `cs2windows.py` | Main Tkinter GUI application using `httpx` (with 3-attempt retry on Skinport), `cloudscraper`, `5%` Skinport commission, liquidity-first sorting, and TRY/EUR/USD currency selection. |
| `cs2.py` / `cs2ex.py` | Earlier `requests`-based Tkinter variant with `12%` commission (`SKINPORT_KOMISYON = 0.12`). |
| `cs2windows.spec` | PyInstaller build specification for packaging `cs2windows.py` into a standalone Windows binary. |
| `dist/cs2windows.exe` | Pre-built Windows executable. |

---

## Requirements & Running

- **Python 3.8+** (with built-in `tkinter`)
- Install dependencies:
  ```bash
  pip install httpx requests cloudscraper colorama
  ```
- Launch from source:
  ```bash
  python cs2windows.py
  ```
- Or run `dist/cs2windows.exe` directly on Windows.
