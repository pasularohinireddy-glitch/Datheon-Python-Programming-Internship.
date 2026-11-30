# 🐍 Datheon Python Programming Internship

**Completed Tasks:** Task 1 — Hangman Game | Task 2 — Investment Portfolio Tracker

> Built as part of the Datheon Python Programming Internship program using Python 3 and the standard library only.

---

## 📁 Project Structure

```
Datheon_Python_Programming_Internship/
├── hangman.py            ← Task 2: Terminal Hangman game with ASCII art
├── portfolio.py          ← Task 3: Investment portfolio tracker + CSV export
├── words.txt             ← (optional) English word list for Hangman
├── constituents.csv      ← (optional) S&P 500 ticker prices for portfolio
└── README.md
```

---

## Task 1 — 🪢 Hangman Game (`hangman.py`)

A terminal-based word-guessing game built with pure Python 3.

### Features
| Feature | Detail |
|---|---|
| ASCII gallows art | 7 progressive stages (0 → 6 wrong guesses) |
| Word source | Loads `words.txt` automatically; falls back to built-in bank |
| Duplicate protection | Re-prompts without penalty on repeated letters |
| Score tracking | Cumulative win/loss counter across replays |
| Cross-platform | `cls` on Windows, `clear` on Linux/macOS |

### Run
```bash
# Optional: place words.txt (google-10000-english-no-swears.txt) in same folder
python hangman.py
```

### ASCII Gallows Preview
```
  +---+
  |   |
  O   |     ← head (wrong guess 1)
 /|\  |     ← body + arms (wrong guesses 2–4)
 / \  |     ← legs (wrong guesses 5–6) → GAME OVER
      |
=========
```

---

## Task 2 — 📈 Stock Portfolio Performance Tracker (`portfolio.py`)

A menu-driven portfolio management utility that calculates P&L and exports to CSV.

### Features
| Feature | Detail |
|---|---|
| Add/update/remove holdings | Interactive prompts for ticker, shares, buy price |
| Automatic price lookup | 50+ built-in S&P 500 prices; loads `constituents.csv` if present |
| P&L calculation | Invested capital vs market value, gain/loss in $ and % |
| CSV export | Writes `portfolio_summary.csv` with timestamp and totals row |
| Console table | Formatted summary with per-holding and portfolio totals |

### Run
```bash
# Optional: place constituents.csv (S&P 500 dataset) in same folder
python portfolio.py
```

### Sample Console Output
```
  Ticker    Shares   Buy $   Curr $     Invested      Mkt Val    G/L ($)   G/L (%)
  ──────────────────────────────────────────────────────────────────────────────────
  AAPL      10.00   150.00   189.30     1,500.00     1,893.00    +393.00   +26.20%
  NVDA       5.00   600.00   875.40     3,000.00     4,377.00  +1,377.00   +45.90%
  ──────────────────────────────────────────────────────────────────────────────────
  TOTAL                                4,500.00     6,270.00  +1,770.00   +39.33%
```

---

## Requirements

- **Python 3.9+** — standard library only (`csv`, `os`, `random`, `datetime`)
- No external packages required
