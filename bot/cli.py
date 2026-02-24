import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from typing import Optional
from dotenv import load_dotenv

import typer
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich import print as rprint

from bot.client import BinanceFuturesClient
from bot.orders import OrderManager
from bot.validators import validate_symbol, validate_side, validate_order_type, validate_quantity, validate_price
from bot.logging_config import logger

load_dotenv()

app = typer.Typer(help="Binance Futures Testnet Trading Bot (USDT-M)", add_completion=False)
console = Console()

def get_client() -> BinanceFuturesClient:
    api_key = os.getenv("BINANCE_API_KEY")
    api_secret = os.getenv("BINANCE_API_SECRET")
    
    if not api_key or not api_secret:
        console.print("[bold red]Error:[/bold red] BINANCE_API_KEY and BINANCE_API_SECRET must be set in .env file.")
        raise typer.Exit(code=1)
        
    return BinanceFuturesClient(api_key=api_key, api_secret=api_secret)

@app.command()
def place_order(
    symbol: str = typer.Argument(..., help="Trading symbol, e.g. BTCUSDT"),
    side: str = typer.Argument(..., help="BUY or SELL"),
    order_type: str = typer.Argument(..., help="MARKET, LIMIT, STOP_MARKET, or TAKE_PROFIT_MARKET"),
    quantity: float = typer.Argument(..., help="Order quantity in base asset"),
    price: Optional[float] = typer.Option(None, "--price", "-p", help="Limit price (required for LIMIT orders)"),
    stop_price: Optional[float] = typer.Option(None, "--stop-price", "-s", help="Stop trigger price (required for STOP/TAKE_PROFIT)")
):
    """
    Places an order on the Binance Futures Testnet.
    """
    # 1. Validation
    try:
        v_symbol = validate_symbol(symbol)
        v_side = validate_side(side)
        v_type = validate_order_type(order_type)
        v_qty = validate_quantity(quantity)
        v_price = validate_price(price, v_type)
    except ValueError as e:
        console.print(f"[bold red]Validation Error:[/bold red] {e}")
        logger.warning(f"Validation Error input={symbol},{side},{order_type},{quantity},{price}: {e}")
        raise typer.Exit(code=1)

    # Summary Panel before calling API
    summary_table = Table(title="Order Request Summary", show_header=False)
    summary_table.add_column("Property", style="cyan")
    summary_table.add_column("Value", style="magenta")
    
    summary_table.add_row("Symbol", v_symbol)
    summary_table.add_row("Side", v_side)
    summary_table.add_row("Type", v_type)
    summary_table.add_row("Quantity", str(v_qty))
    if v_price:
        summary_table.add_row("Price", str(v_price))
    if stop_price:
        summary_table.add_row("Stop Price", str(stop_price))
        
    console.print(summary_table)

    # 2. Execution
    try:
        client = get_client()
        manager = OrderManager(client)
        
        with console.status("[bold green]Placing order...[/bold green]"):
            response = manager.place_order(
                symbol=v_symbol,
                side=v_side,
                order_type=v_type,
                quantity=v_qty,
                price=v_price,
                stop_price=stop_price
            )
            
        # 3. Output Results
        order_id = response.get("orderId")
        status = response.get("status")
        executed = response.get("executedQty", "0")
        avg_price = response.get("avgPrice", "0.0")
        
        result_text = (
            f"[bold green]Success![/bold green] Order placed successfully.\n\n"
            f"[cyan]Order ID:[/cyan] {order_id}\n"
            f"[cyan]Status:[/cyan] {status}\n"
            f"[cyan]Executed Qty:[/cyan] {executed}\n"
            f"[cyan]Avg Price:[/cyan] {avg_price}"
        )
        
        console.print(Panel(result_text, title="Order Response Details", expand=False))
        
    except Exception as e:
        console.print(f"\n[bold red]Execution Failed:[/bold red] {e}")
        raise typer.Exit(code=1)
        
@app.command()
def ping():
    """Test connection to Binance Futures API."""
    try:
        client = get_client()
        client.ping()
        console.print("[bold green]Ping successful![/bold green] Connected to Binance Testnet.")
    except Exception as e:
        console.print(f"[bold red]Ping failed:[/bold red] {e}")
        raise typer.Exit(code=1)

if __name__ == "__main__":
    app()
