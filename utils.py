"""
Utility functions for anti-detection and helpers
"""

from fake_useragent import UserAgent
import random
import logging
from datetime import datetime

# Initialize user agent generator
ua = UserAgent()

def get_random_user_agent() -> str:
    """
    Returns a random realistic browser user-agent string.
    
    Returns:
        str: Random user-agent
    """
    return ua.random


def get_random_delay(min_seconds: float = 1.5, max_seconds: float = 4.0) -> float:
    """
    Generate random delay for human-like behavior.
    
    Args:
        min_seconds: Minimum delay in seconds
        max_seconds: Maximum delay in seconds
        
    Returns:
        float: Random delay time
    """
    return random.uniform(min_seconds, max_seconds)


def setup_logging(log_file: str = "logs/scraper.log") -> logging.Logger:
    """
    Configure logging to both file and console.
    
    Args:
        log_file: Path to log file
        
    Returns:
        logging.Logger: Configured logger instance
    """
    logger = logging.getLogger("RemoteOKScraper")
    logger.setLevel(logging.INFO)
    
    # File handler
    file_handler = logging.FileHandler(log_file, encoding='utf-8')
    file_handler.setLevel(logging.INFO)
    
    # Console handler
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)
    
    # Formatter
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    
    file_handler.setFormatter(formatter)
    console_handler.setFormatter(formatter)
    
    logger.addHandler(file_handler)
    logger.addHandler(console_handler)
    
    return logger