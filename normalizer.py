"""
Data normalization and cleaning functions
"""

import re
from datetime import datetime, timedelta
from typing import Optional


def normalize_date(date_str: str) -> str:
    """
    Convert relative date strings to ISO 8601 format.
    
    Examples:
        "1d ago" -> "2025-12-28"
        "3w ago" -> "2025-12-07"
        "2mo ago" -> "2025-10-28"
    
    Args:
        date_str: Relative date string from RemoteOK
        
    Returns:
        str: ISO 8601 formatted date (YYYY-MM-DD) or original string if unparseable
    """
    if not date_str or date_str == "N/A":
        return "N/A"
    
    today = datetime.now()
    
    # Match pattern like "1d", "3w", "2mo"
    match = re.search(r'(\d+)\s*(d|w|mo|m|y)', date_str.lower())
    
    if not match:
        return date_str  # Return as-is if can't parse
    
    value = int(match.group(1))
    unit = match.group(2)
    
    # Calculate date based on unit
    if unit == 'd':
        date = today - timedelta(days=value)
    elif unit == 'w':
        date = today - timedelta(weeks=value)
    elif unit in ['mo', 'm']:
        date = today - timedelta(days=value * 30)  # Approximation
    elif unit == 'y':
        date = today - timedelta(days=value * 365)  # Approximation
    else:
        return date_str
    
    return date.strftime('%Y-%m-%d')


def clean_text(text: Optional[str]) -> str:
    """
    Clean and normalize text fields.
    
    - Strips leading/trailing whitespace
    - Replaces multiple spaces with single space
    - Removes newlines and tabs
    - Returns "N/A" for None/empty strings
    
    Args:
        text: Raw text string
        
    Returns:
        str: Cleaned text or "N/A"
    """
    if not text or not text.strip():
        return "N/A"
    
    # Remove newlines, tabs, and extra spaces
    cleaned = re.sub(r'\s+', ' ', text.strip())
    
    return cleaned


def clean_salary(salary_str: Optional[str]) -> str:
    """
    Normalize salary information.
    
    Args:
        salary_str: Raw salary string
        
    Returns:
        str: Cleaned salary or "N/A"
    """
    if not salary_str or not salary_str.strip():
        return "N/A"
    
    # Remove extra whitespace
    cleaned = re.sub(r'\s+', ' ', salary_str.strip())
    
    # If it's just a dash or placeholder, return N/A
    if cleaned in ['-', '—', 'N/A', '']:
        return "N/A"
    
    return cleaned


def clean_tags(tags_str: Optional[str]) -> str:
    """
    Clean and format skill tags.
    
    Args:
        tags_str: Comma-separated tags string
        
    Returns:
        str: Cleaned, comma-separated tags or "N/A"
    """
    if not tags_str or not tags_str.strip():
        return "N/A"
    
    # Split, strip each tag, filter empty ones
    tags = [tag.strip() for tag in tags_str.split(',') if tag.strip()]
    
    if not tags:
        return "N/A"
    
    return ", ".join(tags)