# shared/validators.py

import re
from typing import List, Optional
from urllib.parse import urlparse


def validate_url(url: str) -> bool:
    """Validate if a string is a valid URL"""
    try:
        result = urlparse(url)
        return all([result.scheme, result.netloc])
    except:
        return False


def validate_email(email: str) -> bool:
    """Validate email format"""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None


def validate_percentage(value: float) -> bool:
    """Validate percentage is between 0 and 100"""
    return 0 <= value <= 100


def validate_positive_number(value: float) -> bool:
    """Validate number is positive"""
    return value > 0


def validate_competitors_list(competitors: List[str], min_count: int = 3) -> bool:
    """Validate that we have minimum number of competitors"""
    return len(competitors) >= min_count


def validate_distribution_sum(distribution: dict, target: float = 1.0, tolerance: float = 0.01) -> bool:
    """Validate that distribution values sum to target (usually 1.0 or 100)"""
    total = sum(distribution.values())
    return abs(total - target) < tolerance


def sanitize_competitor_name(name: str) -> str:
    """Sanitize competitor name for use in filenames"""
    # Remove special characters, keep alphanumeric and spaces
    sanitized = re.sub(r'[^\w\s-]', '', name)
    # Replace spaces with underscores
    sanitized = sanitized.replace(' ', '_')
    # Convert to lowercase
    return sanitized.lower()


def validate_price_range(price: float, min_price: float = 0.01, max_price: float = 100000) -> bool:
    """Validate price is in reasonable range"""
    return min_price <= price <= max_price


def validate_plan_name(name: str) -> bool:
    """Validate plan name is not empty and has reasonable length"""
    return name and 1 <= len(name) <= 50


def parse_competitors_from_input(input_str: str) -> List[str]:
    """Parse competitors from comma-separated input"""
    competitors = [c.strip() for c in input_str.split(',')]
    return [c for c in competitors if c]  # Filter empty strings
