# Binance Futures Testnet Trading Bot

A Python-based trading bot that enables placing orders on the Binance Futures Testnet (USDT-M) using a clear, separated architecture. Delivered with both a robust **CLI tool** and a premium **Interactive UI / Web Dashboard**.

## Features
- **CLI** interface with robust input validation.
- **REST API** backend implemented using FastAPI.
- **Premium UI** with Dark-Neon styling and live API status pings, and built-in toast notifications (no dummy javascript alerts).
- Support for MARKET, LIMIT, STOP_MARKET, and TAKE_PROFIT_MARKET order types.
- Centralized logging of all API interactions.

---

## 🚀 Setup Instructions

1. **Prerequisites**: Python 3.9+
2. **Clone / Unzip** this repository and navigate to the root directory `trading_bot/`.
3. **Install Dependencies**:
```bash
pip install -r requirements.txt
```
4. **Environment Variables**:
Create a `.env` file in the root directory and add your Testnet API Keys (refer to `.env.example`):
```env
BINANCE_API_KEY="your_api_key_here"
BINANCE_API_SECRET="your_api_secret_here"
```

---

## 💻 How to Run Examples (CLI)

The CLI is built with Typer to provide a simple, robust interface.

* **Check connection**:
  ```bash
  python bot/cli.py ping
  ```

* **Place a MARKET order (BUY)**:
  ```bash
  python bot/cli.py place-order BTCUSDT BUY MARKET 0.001
  ```

* **Place a LIMIT order (SELL)**:
  ```bash
  python bot/cli.py place-order BTCUSDT SELL LIMIT 0.001 --price 65000.0
  ```

Output details with clearly parsed JSON orderId, status execution will be displayed in the console immediately, and the full HTTP requests/responses will be logged strictly to `logs/trading_bot.log`. 

---

## 🎨 How to Run the Premium UI

If you want to place orders visually with our custom dark-neon React interface:

1. **Start the Backend API Server**:
   ```bash
   python api.py
   ```
   *The FastAPI server will start at `http://localhost:8000`*

2. **Open the Dashboard**:
   - Double click the `index.html` file in your browser.
   - The UI will automatically ping the backend and indicate "Connected" in the top right.
   - You can enter your orders through the clean form. Errors & Successes are caught and popped up natively using non-blocking Toasts.

---

## 🧠 Assumptions & Design Choices

1. **API Selection**: Built with `httpx` (direct REST) over `python-binance` to demonstrate a strong understanding of manual HTTP signatures (HMAC SHA256), robust error catching at the network level, and proper payload structuring.
2. **UI Implementation**: Delivered as an HTML single-page-application utilizing Tailwind over CDNs rather than a bundled React/Vite app to keep requirements minimal while still fulfilling the "premium" design condition natively attaching a form directly to the API without mocking anything.
3. **Validation**: We validate constraints mathematically *before* making the API request. Only requests passing standard syntax criteria hit Binance servers.
