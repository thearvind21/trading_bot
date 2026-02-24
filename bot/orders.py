from typing import Dict, Any, Optional
from bot.client import BinanceFuturesClient
from bot.logging_config import logger

class OrderManager:
    """Handles order placement logic using the API Client."""
    
    def __init__(self, client: BinanceFuturesClient):
        self.client = client
        logger.info("OrderManager initialized.")

    def place_order(
        self, 
        symbol: str, 
        side: str, 
        order_type: str, 
        quantity: float, 
        price: Optional[float] = None,
        stop_price: Optional[float] = None
    ) -> Dict[str, Any]:
        """
        Places an order on Binance Futures. Validate inputs before calling!
        """
        params = {
            "symbol": symbol,
            "side": side,
            "type": order_type,
            "quantity": quantity
        }
        
        if order_type in ("LIMIT", "STOP", "TAKE_PROFIT"):
            params["timeInForce"] = "GTC" # Good Till Cancelled is required for limits
            params["price"] = price
            
        if order_type in ("STOP_MARKET", "TAKE_PROFIT_MARKET", "STOP", "TAKE_PROFIT"):
            # A stop price is required
            if not stop_price:
                raise ValueError(f"stop_price is required for order_type={order_type}")
            params["stopPrice"] = stop_price

        logger.info(f"Attempting to place {side} {order_type} order for {quantity} {symbol}.")
        
        # Endpoint for new order
        endpoint = "/fapi/v1/order"
        
        try:
            response = self.client.request("POST", endpoint, params=params, signed=True)
            
            # Extract important fields for clear output
            order_id = response.get("orderId")
            status = response.get("status")
            executed_qty = response.get("executedQty", "0")
            avg_price = response.get("avgPrice", "0.0")
            
            logger.info(f"Order Placed successfully: ID={order_id}, Status={status}, Exec={executed_qty} @ {avg_price}")
            return response
            
        except Exception as e:
            logger.error(f"Order placement failed for {symbol}: {str(e)}")
            raise

