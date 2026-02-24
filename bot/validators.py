import re
from typing import Optional

def validate_symbol(symbol: str) -> str:
    """Valiates and standardizes the trading symbol."""
    symbol = symbol.strip().upper()
    if not re.match(r"^[A-Z0-9]{3,15}$", symbol):
        raise ValueError(f"Invalid symbol format: {symbol}")
    return symbol

def validate_side(side: str) -> str:
    side = side.strip().upper()
    if side not in ("BUY", "SELL"):
        raise ValueError(f"Invalid side: {side}. Must be BUY or SELL.")
    return side

def validate_order_type(order_type: str) -> str:
    order_type = order_type.strip().upper()
    # Market, Limit, and Stop-Limit as a bonus
    if order_type not in ("MARKET", "LIMIT", "STOP_MARKET", "TAKE_PROFIT_MARKET"):
        raise ValueError(f"Invalid order type: {order_type}. Allowed: MARKET, LIMIT, STOP_MARKET, TAKE_PROFIT_MARKET.")
    return order_type

def validate_quantity(quantity: float) -> float:
    try:
        qty = float(quantity)
    except ValueError:
        raise ValueError(f"Quantity must be a number: {quantity}")
    
    if qty <= 0:
        raise ValueError(f"Quantity must be greater than 0: {qty}")
    return qty

def validate_price(price: Optional[float], order_type: str) -> Optional[float]:
    if order_type in ("LIMIT", "STOP", "TAKE_PROFIT"):
        if price is None:
            raise ValueError(f"Price is required for LIMIT orders.")
        
        try:
            p = float(price)
        except ValueError:
            raise ValueError(f"Price must be a number: {price}")
            
        if p <= 0:
            raise ValueError(f"Price must be greater than 0: {p}")
        return p
    return None
