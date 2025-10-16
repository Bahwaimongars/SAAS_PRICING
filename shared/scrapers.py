# shared/scrapers.py

import re
import time
import random
from typing import Dict, List, Optional
from urllib.parse import urljoin, urlparse


def extract_prices_from_text(text: str) -> List[float]:
    """Extract prices from text content"""
    # Patterns for common price formats
    patterns = [
        r'€\s*(\d+(?:[.,]\d{2})?)',  # €99 or €99.99
        r'(\d+(?:[.,]\d{2})?)\s*€',  # 99€ or 99.99€
        r'\$\s*(\d+(?:[.,]\d{2})?)',  # $99 or $99.99
        r'(\d+(?:[.,]\d{2})?)\s*\$',  # 99$ or 99.99$
        r'(\d+(?:[.,]\d{2})?)\s*(?:EUR|USD)',  # 99 EUR
    ]

    prices = []
    for pattern in patterns:
        matches = re.findall(pattern, text)
        for match in matches:
            try:
                price = float(match.replace(',', '.'))
                if 1 <= price <= 10000:  # Reasonable price range
                    prices.append(price)
            except ValueError:
                continue

    return prices


def detect_pricing_model(text: str) -> str:
    """Detect pricing model from page content"""
    text_lower = text.lower()

    if any(keyword in text_lower for keyword in ['per user', 'per seat', 'per member', '/user']):
        return 'per_user'
    elif any(keyword in text_lower for keyword in ['usage based', 'pay as you go', 'consumption']):
        return 'usage_based'
    elif any(keyword in text_lower for keyword in ['flat rate', 'flat fee', 'unlimited users']):
        return 'flat_rate'
    else:
        return 'unknown'


def detect_free_trial(text: str) -> tuple:
    """Detect if free trial is offered and duration"""
    text_lower = text.lower()

    if any(keyword in text_lower for keyword in ['free trial', 'try free', 'trial period']):
        # Try to extract duration
        duration_match = re.search(r'(\d+)\s*(?:day|days|jours)', text_lower)
        if duration_match:
            return True, int(duration_match.group(1))
        return True, 14  # Default duration

    return False, 0


def categorize_plan_tier(plan_name: str) -> str:
    """Categorize plan into tier (basic/pro/enterprise)"""
    name_lower = plan_name.lower()

    if any(word in name_lower for word in ['free', 'basic', 'starter', 'solo', 'individual', 'essential']):
        return 'basic'
    elif any(word in name_lower for word in ['enterprise', 'business', 'premium', 'unlimited', 'corporate', 'ultimate']):
        return 'enterprise'
    elif any(word in name_lower for word in ['pro', 'professional', 'team', 'growth', 'plus', 'standard']):
        return 'pro'
    else:
        return 'pro'  # Default to pro


def extract_features_from_list(html_content: str) -> List[str]:
    """Extract features from HTML list items"""
    # Simple regex to extract text from <li> tags
    pattern = r'<li[^>]*>(.*?)</li>'
    matches = re.findall(pattern, html_content, re.DOTALL | re.IGNORECASE)

    features = []
    for match in matches:
        # Remove HTML tags
        clean_text = re.sub(r'<[^>]+>', '', match)
        # Remove extra whitespace
        clean_text = ' '.join(clean_text.split())
        # Remove checkmarks and bullets
        clean_text = clean_text.replace('✓', '').replace('✔', '').replace('•', '').strip()

        if clean_text and len(clean_text) > 3:
            features.append(clean_text)

    return features[:10]  # Limit to 10 features


def search_pricing_page_url(base_url: str, page_content: str) -> Optional[str]:
    """Search for pricing page link in content"""
    # Common pricing page patterns
    patterns = [
        r'href=["\']([^"\']*(?:pricing|plans|tarifs)[^"\']*)["\']',
        r'href=["\']([^"\']*price[^"\']*)["\']',
    ]

    for pattern in patterns:
        matches = re.findall(pattern, page_content, re.IGNORECASE)
        if matches:
            pricing_url = matches[0]
            # Convert relative URL to absolute
            return urljoin(base_url, pricing_url)

    return None


def normalize_currency_to_eur(amount: float, currency: str, exchange_rates: Optional[Dict] = None) -> float:
    """Convert currency to EUR"""
    if currency == 'EUR':
        return amount

    # Default exchange rates (should be updated from API in production)
    default_rates = {
        'USD': 0.92,
        'GBP': 1.16,
        'CAD': 0.68,
    }

    rates = exchange_rates or default_rates
    rate = rates.get(currency, 1.0)

    return amount * rate


def generate_random_user_agent() -> str:
    """Generate random user agent for scraping"""
    user_agents = [
        'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:121.0) Gecko/20100101 Firefox/121.0',
        'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.1 Safari/605.1.15',
    ]
    return random.choice(user_agents)


def smart_delay(min_seconds: float = 2.0, max_seconds: float = 5.0):
    """Add random delay to avoid rate limiting"""
    time.sleep(random.uniform(min_seconds, max_seconds))


def sanitize_filename(filename: str) -> str:
    """Sanitize filename for saving"""
    # Remove invalid characters
    filename = re.sub(r'[<>:"/\\|?*]', '', filename)
    # Replace spaces with underscores
    filename = filename.replace(' ', '_')
    # Limit length
    return filename[:200]


def extract_company_name_from_url(url: str) -> str:
    """Extract company name from URL"""
    parsed = urlparse(url)
    domain = parsed.netloc

    # Remove www. and common TLDs
    name = domain.replace('www.', '').split('.')[0]

    # Capitalize first letter
    return name.capitalize()
