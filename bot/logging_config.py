import logging
import os
from logging.handlers import RotatingFileHandler
from pathlib import Path

# Create logs directory if it doesn't exist
try:
    LOG_DIR = Path("bot_logs")
    LOG_DIR.mkdir(exist_ok=True)
    LOG_FILE = LOG_DIR / "trading_bot.log"
except OSError:
    LOG_FILE = Path("trading_bot.log")

def setup_logger(name: str = "trading_bot", level: int = logging.INFO) -> logging.Logger:
    """Sets up the application logger with console and file handlers."""
    logger = logging.getLogger(name)
    
    if not logger.handlers:
        logger.setLevel(level)

        # File Handler (Rotating)
        file_handler = RotatingFileHandler(
            LOG_FILE, maxBytes=5 * 1024 * 1024, backupCount=2
        )
        file_handler.setLevel(level)
        
        # Console Handler
        console_handler = logging.StreamHandler()
        console_handler.setLevel(logging.WARNING) # Only log warnings+ to console to keep CLI clean
        
        # Formatter
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        file_handler.setFormatter(formatter)
        console_handler.setFormatter(formatter)

        logger.addHandler(file_handler)
        logger.addHandler(console_handler)
        
    return logger

logger = setup_logger()
