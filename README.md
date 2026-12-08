# NVDA Live Tracker

**Zero-dependency local NVDA (NASDAQ) quote tracker and non-custodial Solana `NVDAx` trading interface—no API keys, no `pip install`, and no browser CORS workarounds.**

[![Release](https://img.shields.io/github/v/release/Osaka-Research/nvda-live-tracker)](https://github.com/Osaka-Research/nvda-live-tracker/releases)
[![Python](https://img.shields.io/badge/Python-3.x%20(stdlib%20only)-3776AB?logo=python&logoColor=white)](server.py)
[![Solana](https://img.shields.io/badge/Solana-Mainnet%20(NVDAx)-9945FF?logo=solana&logoColor=white)](static/index.html)
[![Stars](https://img.shields.io/github/stars/Osaka-Research/nvda-live-tracker?style=social)](https://github.com/Osaka-Research/nvda-live-tracker/stargazers)

[Quick Start](#quick-start) · [Why This Exists](#why-this-exists) · [Features](#features) · [How It Works](#how-it-works) · [API & Reference](#api--reference)

```mermaid
flowchart LR
    B["Browser (localhost:8765)"] -->|"GET /api/quote (every 5s)"| S["server.py (Python stdlib)"]
    S -->|"HTTPS GET 1m/1d chart"| Y["Yahoo Finance API"]
    B -->|"Connect & sign tx"| P["Phantom Wallet"]
    B -->|"Balances & RPC"| R["Solana Mainnet RPC"]
    B -->|"Spot quote & swap"| JS["Jupiter Swap v1"]
    B -->|"Collateral & borrow (Vault #80)"| JL["Jupiter Lend v1"]
```

---

## Why This Exists

Tracking live NVDA price action alongside on-chain tokenized equity (`NVDAx`) usually means juggling brokerage logins, paid market-data API keys, browser CORS errors, or bloated Node/React build pipelines. `nvda-live-tracker` strips that down to two readable files (`server.py` and `static/index.html`) that run anywhere Python 3 is installed.

| Dimension | `nvda-live-tracker` | Typical Market + DeFi Dashboard |
| :--- | :--- | :--- |
| **Runtime dependencies** | Python 3 standard library only (`0` packages) | Node.js, bundlers, `pip` / `npm` dependency trees |
| **Market data API key** | None required (proxied Yahoo Finance chart endpoint) | Paid API keys and rate-limit tiers |
| **Browser CORS handling** | Built-in local proxy at `GET /api/quote` | External proxy service or browser extensions |
| **Wallet custody** | Non-custodial; Phantom signs every mainnet transaction | Custodial exchange accounts or embedded key management |
| **DeFi execution rails** | Direct Jupiter Swap v1 + Jupiter Lend v1 (Vault `#80`) | Separate DEX and lending tabs |

---

## Features

- **5-Second Live NVDA Quote Feed:** Polls `/api/quote` every 5 seconds with `Cache-Control: no-store`, displaying current price, dollar/percentage change, previous close, day high/low, volume, and last-trade timestamp.
- **Zero-Key Yahoo Finance Proxy:** `server.py` fetches `chart/NVDA?interval=1m&range=1d` server-side via `urllib.request`, avoiding browser CORS blocks without storing credentials.
- **Traditional vs. Crypto Shorting Guide:** Built-in reference comparing classic brokerage margin shorts, put options, and inverse ETFs against on-chain `NVDAx` perpetuals, spot timing, and DeFi collateral flows.
- **Non-Custodial Jupiter Spot Swaps:** Connect Phantom to inspect `SOL`, `NVDAx`, and `USDC` balances, fetch live Jupiter Swap v1 quotes (`50 bps` slippage), and sign `NVDAx <-> USDC` mainnet swaps with Solscan links.
- **Jupiter Lend Collateral & Borrow:** Query open `NVDAx` positions in Jupiter Lend (`main` market, vault `#80`), deposit `NVDAx` as collateral, and borrow `USDC` directly from your wallet.

---

## Quick Start

### 1. Clone the repository

```bash
git clone https://github.com/Osaka-Research/nvda-live-tracker.git
cd nvda-live-tracker
```

### 2. Start the local server

```bash
python3 server.py
```

Expected output:

```text
NVDA tracker running at http://localhost:8765
```

### 3. Open the tracker and verify the API

Open [http://localhost:8765](http://localhost:8765) in a browser (with [Phantom](https://phantom.app/) installed if you plan to connect a wallet), or verify the quote proxy from the terminal:

```bash
curl -s http://localhost:8765/api/quote
```

Example response fields (values are illustrative):

```json
{
  "symbol": "NVDA",
  "price": 135.42,
  "prevClose": 134.1,
  "change": 1.32,
  "changePct": 0.98,
  "dayHigh": 136.15,
  "dayLow": 133.8,
  "volume": 41250000,
  "currency": "USD",
  "asOf": 1733760000
}
```

---

## How It Works

1. **HTTP & Static Serving (`server.py`):** Starts a `ThreadingHTTPServer` bound to `0.0.0.0:8765`. Requests to `/` serve `static/index.html` with path-traversal checks against `STATIC_DIR`.
2. **Quote Proxy (`GET /api/quote`):** Fetches Yahoo Finance's 1-minute intraday chart payload for `NVDA`, computes price change and percentage change from `regularMarketPrice` and `previousClose`, and returns JSON (or HTTP `502` with `{"error": "..."}` if upstream fails).
3. **Client-Side Solana Execution (`static/index.html`):** Loads `@solana/web3.js@1.98.0` in the browser, connects to `window.solana` (Phantom), builds versioned transactions via Jupiter Swap / Jupiter Lend APIs, and prompts your wallet to sign and send directly to Solana mainnet.

### Repository Layout

```text
nvda-live-tracker/
├── server.py           # ThreadingHTTPServer static host + /api/quote Yahoo proxy (port 8765)
└── static/
    └── index.html      # Dark-mode quote UI, shorting guide, Phantom + Jupiter Swap/Lend client
```

---

## API & Reference

### Local Server Endpoints

| Method & Path | Response Type | Description |
| :--- | :--- | :--- |
| `GET /` | `text/html` | Serves `static/index.html` |
| `GET /api/quote` | `application/json` | Returns normalized `NVDA` quote JSON with `Cache-Control: no-store` (`502` on upstream error) |

### Verified Constants & External Endpoints

| Parameter | Value | Source |
| :--- | :--- | :--- |
| **Server Bind & Port** | `0.0.0.0:8765` | [`server.py`](server.py#L80-L82) |
| **Yahoo Finance Upstream** | `https://query1.finance.yahoo.com/v8/finance/chart/NVDA?interval=1m&range=1d` | [`server.py`](server.py#L11) |
| **Quote Poll Interval** | `5000` ms (`5s`) | [`static/index.html`](static/index.html#L277) |
| **`NVDAx` SPL Mint** | `Xsc9qvGR1efVDFGLrVsmkzv3qi45LTBjeUKSPmx9qEh` (`8` decimals) | [`static/index.html`](static/index.html#L280-L282) |
| **`USDC` SPL Mint** | `EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v` (`6` decimals) | [`static/index.html`](static/index.html#L281-L283) |
| **Solana RPC Endpoint** | `https://api.mainnet-beta.solana.com` | [`static/index.html`](static/index.html#L285) |
| **Jupiter Swap API** | `https://lite-api.jup.ag/swap/v1` (`slippageBps=50`) | [`static/index.html`](static/index.html#L286) |
| **Jupiter Lend API** | `https://api.jup.ag/lend/v1` (`market=main`, `vaultId=80`) | [`static/index.html`](static/index.html#L284-L287) |

> [!WARNING]
> **Mainnet & Market Data Disclaimer:** Market quotes from Yahoo Finance are delayed/best-effort and not intended for execution pricing. Wallet actions in `static/index.html` sign and broadcast **real Solana mainnet transactions** with real funds—verify every quote, token amount, and Phantom approval prompt before signing. This repository is provided as unaudited example code and is not financial advice.

---

## Contributing

Issues and pull requests are welcome. Because the project intentionally avoids third-party Python or Node dependencies, please keep changes compatible with stock Python 3 and vanilla browser APIs.

If this project saved you time, consider starring the repo so others can find it.
