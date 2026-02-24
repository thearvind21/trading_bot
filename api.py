import os
from typing import Optional
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, ConfigDict
from dotenv import load_dotenv

from bot.client import BinanceFuturesClient
from bot.orders import OrderManager
from bot.validators import validate_symbol, validate_side, validate_order_type, validate_quantity, validate_price
from bot.logging_config import logger

load_dotenv()

app = FastAPI(title="Binance Futures Trading Bot API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # Allow all origins for local testing
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

def get_client() -> BinanceFuturesClient:
    api_key = os.getenv("BINANCE_API_KEY")
    api_secret = os.getenv("BINANCE_API_SECRET")
    
    if not api_key or not api_secret:
        raise HTTPException(status_code=500, detail="BINANCE_API_KEY and BINANCE_API_SECRET must be set in .env file.")
        
    return BinanceFuturesClient(api_key=api_key, api_secret=api_secret)

class OrderRequest(BaseModel):
    symbol: str
    side: str
    order_type: str
    quantity: float
    price: Optional[float] = None
    stop_price: Optional[float] = None

@app.post("/api/orders/place")
async def place_order(req: OrderRequest):
    logger.info(f"API Request to place order received: {req}")
    
    try:
        v_symbol = validate_symbol(req.symbol)
        v_side = validate_side(req.side)
        v_type = validate_order_type(req.order_type)
        v_qty = validate_quantity(req.quantity)
        v_price = validate_price(req.price, v_type)
    except ValueError as e:
        logger.warning(f"API Validation Error: {e}")
        raise HTTPException(status_code=400, detail=str(e))
        
    try:
        client = get_client()
        manager = OrderManager(client)
        
        response = manager.place_order(
            symbol=v_symbol,
            side=v_side,
            order_type=v_type,
            quantity=v_qty,
            price=v_price,
            stop_price=req.stop_price
        )
        
        return {
            "success": True,
            "message": "Order placed successfully",
            "order": {
                "orderId": response.get("orderId"),
                "status": response.get("status"),
                "executedQty": response.get("executedQty", "0"),
                "avgPrice": response.get("avgPrice", "0.0")
            }
        }
        
    except Exception as e:
        logger.error(f"API API Execution failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/ping")
async def ping():
    try:
        client = get_client()
        client.ping()
        return {"success": True, "message": "Connected to Binance Testnet."}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
