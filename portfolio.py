"""
╔══════════════════════════════════════════════════════════════╗
║       I N V E S T M E N T   P O R T F O L I O              ║
║              T R A C K E R                                   ║
║   Tracks holdings • Computes gain/loss • Exports to CSV      ║
╚══════════════════════════════════════════════════════════════╝
"""

import csv
import os
import datetime

# ─────────────────────────── Built-in Price Snapshot ────────────────────────
# Simulated "current market prices" for common S&P 500 tickers.
# Replace with live prices via yfinance if network is available:
#   import yfinance as yf
#   price = yf.Ticker(ticker).fast_info["last_price"]

SAMPLE_PRICES: dict[str, float] = {
    "AAPL":  189.30,  "MSFT":  415.50,  "GOOGL": 175.80,  "AMZN":  186.40,
    "NVDA":  875.40,  "META":  505.00,  "TSLA":  175.20,  "BRK.B": 390.00,
    "JPM":   199.80,  "V":     278.60,  "UNH":   520.30,  "XOM":   114.50,
    "JNJ":   152.40,  "WMT":   182.00,  "MA":    467.20,  "PG":    162.80,
    "HD":    345.70,  "CVX":   155.60,  "MRK":   128.90,  "ABBV":  167.40,
    "KO":     60.20,  "PEP":   168.30,  "COST":  730.50,  "AVGO":  165.80,
    "MCD":   288.40,  "CSCO":   49.60,  "ACN":   316.20,  "LIN":   431.70,
    "TMO":   548.90,  "ABT":   107.20,  "DHR":   232.10,  "NKE":    73.40,
    "NEE":    75.30,  "TXN":   194.60,  "PM":    100.80,  "RTX":   101.50,
    "HON":   199.30,  "QCOM":  163.40,  "IBM":   188.70,  "GE":    155.20,
    "AMGN":  312.40,  "SBUX":   76.90,  "CAT":   350.20,  "BA":    183.60,
    "GS":    467.80,  "MS":     94.30,  "BLK":   818.50,  "SPGI":  437.60,
    "SPY":   528.40,  "QQQ":   453.20,  "DIA":   391.00,  "IWM":   206.80,
}

OUTPUT_CSV = "portfolio_summary.csv"


# ─────────────────────────── Helper Utilities ────────────────────────────────

def clear() -> None:
    os.system("cls" if os.name == "nt" else "clear")


def divider(char: str = "─", width: int = 62) -> None:
    print("  " + char * width)


def load_csv_prices(filepath: str) -> dict[str, float]:
    """
    Optionally load ticker → price mapping from a local CSV.
    Expects columns: Symbol, Price  (or falls back gracefully).
    """
    prices: dict[str, float] = {}
    if not os.path.isfile(filepath):
        return prices
    with open(filepath, newline="", encoding="utf-8") as fh:
        reader = csv.DictReader(fh)
        for row in reader:
            sym = (row.get("Symbol") or row.get("Ticker") or "").strip().upper()
            raw = (row.get("Price") or row.get("Last Sale") or "").strip().lstrip("$")
            if sym and raw:
                try:
                    prices[sym] = float(raw)
                except ValueError:
                    pass
    return prices


def get_current_price(ticker: str, price_db: dict[str, float]) -> float | None:
    """
    Look up the current price of a ticker.
    Priority: price_db (CSV-loaded) → SAMPLE_PRICES → manual entry.
    """
    t = ticker.upper()
    if t in price_db:
        return price_db[t]
    if t in SAMPLE_PRICES:
        return SAMPLE_PRICES[t]
    return None


def colour(value: float) -> str:
    """Return a +/− prefixed string for gain/loss display."""
    if value >= 0:
        return f"+{value:.2f}"
    return f"{value:.2f}"


def pct_str(value: float) -> str:
    sign = "+" if value >= 0 else ""
    return f"{sign}{value:.2f}%"


# ─────────────────────────── Core Data Model ─────────────────────────────────

class Holding:
    """Represents a single stock position."""

    def __init__(self, ticker: str, shares: float, buy_price: float, current_price: float):
        self.ticker        = ticker.upper()
        self.shares        = shares
        self.buy_price     = buy_price
        self.current_price = current_price

    @property
    def invested(self) -> float:
        return self.buy_price * self.shares

    @property
    def market_value(self) -> float:
        return self.current_price * self.shares

    @property
    def gain_loss(self) -> float:
        return self.market_value - self.invested

    @property
    def pct_change(self) -> float:
        return (self.gain_loss / self.invested) * 100 if self.invested else 0.0

    def row(self) -> dict:
        return {
            "Ticker":          self.ticker,
            "Shares":          f"{self.shares:.4f}",
            "Buy Price ($)":   f"{self.buy_price:.2f}",
            "Current Price ($)":f"{self.current_price:.2f}",
            "Invested ($)":    f"{self.invested:.2f}",
            "Market Value ($)":f"{self.market_value:.2f}",
            "Gain/Loss ($)":   f"{self.gain_loss:.2f}",
            "Change (%)":      f"{self.pct_change:.2f}",
        }


# ─────────────────────────── Portfolio Operations ────────────────────────────

Portfolio = dict[str, Holding]   # ticker → Holding


def add_holding(portfolio: Portfolio, price_db: dict[str, float]) -> None:
    """Interactive prompt to add or update a holding."""
    divider()
    print("  ADD / UPDATE HOLDING")
    divider()

    ticker = input("  Ticker symbol (e.g. AAPL): ").strip().upper()
    if not ticker:
        print("  ⚠  Ticker cannot be empty.")
        return

    # Shares
    while True:
        raw = input(f"  Number of shares for {ticker}: ").strip()
        try:
            shares = float(raw)
            if shares <= 0:
                raise ValueError
            break
        except ValueError:
            print("  ⚠  Enter a positive number.")

    # Buy price
    while True:
        raw = input(f"  Your buy price per share ($): ").strip().lstrip("$")
        try:
            buy_price = float(raw)
            if buy_price <= 0:
                raise ValueError
            break
        except ValueError:
            print("  ⚠  Enter a valid positive price.")

    # Current price
    current_price = get_current_price(ticker, price_db)
    if current_price is None:
        print(f"  [!] '{ticker}' not found in price database.")
        while True:
            raw = input(f"  Enter current market price for {ticker} ($): ").strip().lstrip("$")
            try:
                current_price = float(raw)
                if current_price <= 0:
                    raise ValueError
                break
            except ValueError:
                print("  ⚠  Enter a valid positive price.")
    else:
        print(f"  [✓] Current price for {ticker}: ${current_price:,.2f}")

    portfolio[ticker] = Holding(ticker, shares, buy_price, current_price)
    print(f"\n  ✅  {ticker} added to portfolio.")


def remove_holding(portfolio: Portfolio) -> None:
    """Remove a holding by ticker."""
    if not portfolio:
        print("  Portfolio is empty.")
        return
    ticker = input("  Ticker to remove: ").strip().upper()
    if ticker in portfolio:
        del portfolio[ticker]
        print(f"  ✅  {ticker} removed.")
    else:
        print(f"  ⚠  '{ticker}' not found in portfolio.")


def display_portfolio(portfolio: Portfolio) -> None:
    """Print a formatted summary table to the console."""
    clear()
    print("""
  ╔══════════════════════════════════════════════════════════════╗
  ║           PORTFOLIO SUMMARY                                  ║
  ╚══════════════════════════════════════════════════════════════╝""")

    if not portfolio:
        print("\n  No holdings yet. Add some stocks first.\n")
        return

    # Header
    divider()
    print(f"  {'Ticker':<8} {'Shares':>8} {'Buy $':>9} {'Curr $':>9} "
          f"{'Invested':>12} {'Mkt Val':>12} {'G/L ($)':>11} {'G/L (%)':>9}")
    divider()

    total_invested = 0.0
    total_value    = 0.0

    for h in portfolio.values():
        total_invested += h.invested
        total_value    += h.market_value
        gl_str  = colour(h.gain_loss)
        pct     = pct_str(h.pct_change)
        print(f"  {h.ticker:<8} {h.shares:>8.2f} {h.buy_price:>9.2f} "
              f"{h.current_price:>9.2f} {h.invested:>12,.2f} "
              f"{h.market_value:>12,.2f} {gl_str:>11} {pct:>9}")

    divider()
    total_gl  = total_value - total_invested
    total_pct = (total_gl / total_invested * 100) if total_invested else 0.0
    print(f"  {'TOTAL':<8} {'':>8} {'':>9} {'':>9} "
          f"{total_invested:>12,.2f} {total_value:>12,.2f} "
          f"{colour(total_gl):>11} {pct_str(total_pct):>9}")
    divider()
    print()


def save_to_csv(portfolio: Portfolio) -> str:
    """Write portfolio holdings to portfolio_summary.csv. Returns file path."""
    if not portfolio:
        print("  ⚠  Nothing to save — portfolio is empty.")
        return ""

    script_dir = os.path.dirname(os.path.abspath(__file__))
    out_path   = os.path.join(script_dir, OUTPUT_CSV)

    fieldnames = [
        "Ticker", "Shares", "Buy Price ($)", "Current Price ($)",
        "Invested ($)", "Market Value ($)", "Gain/Loss ($)", "Change (%)",
    ]

    # Summary rows
    rows = [h.row() for h in portfolio.values()]

    # Totals row
    total_invested = sum(h.invested     for h in portfolio.values())
    total_value    = sum(h.market_value for h in portfolio.values())
    total_gl       = total_value - total_invested
    total_pct      = (total_gl / total_invested * 100) if total_invested else 0.0
    rows.append({
        "Ticker":           "TOTAL",
        "Shares":           "",
        "Buy Price ($)":    "",
        "Current Price ($)":"",
        "Invested ($)":     f"{total_invested:.2f}",
        "Market Value ($)": f"{total_value:.2f}",
        "Gain/Loss ($)":    f"{total_gl:.2f}",
        "Change (%)":       f"{total_pct:.2f}",
    })

    # Metadata header rows
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    with open(out_path, "w", newline="", encoding="utf-8") as fh:
        writer = csv.writer(fh)
        writer.writerow(["Portfolio Summary Report"])
        writer.writerow([f"Generated: {timestamp}"])
        writer.writerow([f"Holdings: {len(portfolio)}"])
        writer.writerow([])                        # blank separator

        dict_writer = csv.DictWriter(fh, fieldnames=fieldnames)
        dict_writer.writeheader()
        dict_writer.writerows(rows)

    print(f"\n  ✅  Saved to: {out_path}")
    return out_path


# ─────────────────────────── Main Menu ───────────────────────────────────────

MENU = """
  ┌─────────────────────────────────────┐
  │   1  Add / Update a holding         │
  │   2  Remove a holding               │
  │   3  View portfolio summary         │
  │   4  Save summary to CSV            │
  │   5  Save + Exit                    │
  │   6  Exit without saving            │
  └─────────────────────────────────────┘
"""


def main() -> None:
    clear()
    print("""
  ╔══════════════════════════════════════════════════════════════╗
  ║       INVESTMENT PORTFOLIO TRACKER                           ║
  ║   Track stocks • Calculate P&L • Export to CSV              ║
  ╚══════════════════════════════════════════════════════════════╝
""")

    # Try to load a local CSV price database (optional)
    script_dir = os.path.dirname(os.path.abspath(__file__))
    csv_path   = os.path.join(script_dir, "constituents.csv")
    price_db   = load_csv_prices(csv_path)
    if price_db:
        print(f"  [✓] Loaded {len(price_db):,} ticker prices from 'constituents.csv'.")
    else:
        print("  [i] Using built-in price snapshot (place constituents.csv here for live data).")

    portfolio: Portfolio = {}

    while True:
        print(MENU)
        choice = input("  Select an option (1–6): ").strip()

        if choice == "1":
            add_holding(portfolio, price_db)

        elif choice == "2":
            remove_holding(portfolio)

        elif choice == "3":
            display_portfolio(portfolio)

        elif choice == "4":
            save_to_csv(portfolio)

        elif choice == "5":
            save_to_csv(portfolio)
            print("  Goodbye! 👋\n")
            break

        elif choice == "6":
            print("  Exiting without saving. Goodbye! 👋\n")
            break

        else:
            print("  ⚠  Please enter a number between 1 and 6.")

        if choice in {"1", "2", "3", "4"}:
            input("\n  [Press Enter to return to menu]")
            clear()


# ─────────────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    main()
