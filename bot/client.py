import hmac
import hashlib
import time
from urllib.parse import urlencode
from typing import Dict, Any, Optional

import httpx

from bot.logging_config import logger

class BinanceFuturesClient:
    """Wrapper for Binance Futures Testnet API requests."""
    
    BASE_URL = "https://testnet.binancefuture.com"

    def __init__(self, api_key: str, api_secret: str):
        self.api_key = api_key
        self.api_secret = api_secret
        self.session = httpx.Client(
            headers={
                "X-MBX-APIKEY": self.api_key,
                "Content-Type": "application/json"
            }
        )
        logger.info("BinanceFuturesClient initialized.")

    def _generate_signature(self, query_string: str) -> str:
        """Generates HMAC SHA256 signature for API requests."""
        return hmac.new(
            self.api_secret.encode('utf-8'),
            query_string.encode('utf-8'),
            hashlib.sha256
        ).hexdigest()

    def _get_timestamp(self) -> int:
        return int(time.time() * 1000)

    def request(self, method: str, endpoint: str, params: Optional[Dict[str, Any]] = None, signed: bool = False) -> Dict[str, Any]:
        """Makes an HTTP request to the Binance API."""
        url = f"{self.BASE_URL}{endpoint}"
        params = params or {}
        
        if signed:
            params['timestamp'] = self._get_timestamp()
            query_string = urlencode(params, doseq=True)
            signature = self._generate_signature(query_string)
            params['signature'] = signature
            
        logger.debug(f"API Request: {method} {url} params: {params}")
        
        try:
            if method == "GET":
                response = self.session.get(url, params=params)
            elif method == "POST":
                # For POST requests, binance typically expects query parameters anyway, but we can pass payload
                # Note: fapi endpoints often accept form data or query params for POSTs.
                response = self.session.post(url, params=params)
            elif method == "DELETE":
                response = self.session.delete(url, params=params)
            else:
                raise ValueError(f"Unsupported HTTP method: {method}")
                
            response.raise_for_status()
            
            # Log successful response nicely
            data = response.json()
            logger.info(f"API Response [Success]: {endpoint} Status={response.status_code}")
            return data
            
        except httpx.HTTPStatusError as e:
            error_data = e.response.json() if e.response.text else str(e)
            logger.error(f"API HTTP Error [{e.response.status_code}]: {endpoint} payload: {params} | {error_data}")
            raise Exception(f"Binance API Error: {error_data}")
        except httpx.RequestError as e:
            logger.error(f"Network Error: {method} {endpoint} | {str(e)}")
            raise Exception(f"Network connection failed: {str(e)}")
            
    # Quick test endpoint
    def ping(self):
        """Test connectivity."""
        return self.request("GET", "/fapi/v1/ping")
