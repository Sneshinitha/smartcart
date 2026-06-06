import json
import os
from datetime import datetime

FILE = 'data/price_history.json'


def save_price(product_name, platform, price):
    history = []
    if os.path.exists(FILE):
        try:
            with open(FILE, 'r') as f:
                history = json.load(f)
        except:
            history = []

    today = datetime.now().strftime('%Y-%m-%d')

    already_saved = any(
        h.get('product') == product_name.lower() and
        h.get('platform') == platform and
        h.get('date') == today
        for h in history
    )

    if not already_saved:
        history.append({
            'product': product_name.lower(),
            'platform': platform,
            'price': float(price),
            'date': today
        })
        with open(FILE, 'w') as f:
            json.dump(history, f, indent=2)


def get_history(product_name, platform):
    if not os.path.exists(FILE):
        return []
    try:
        with open(FILE, 'r') as f:
            history = json.load(f)
    except:
        return []

    filtered = [
        {'date': h['date'], 'price': h['price']}
        for h in history
        if h.get('product') == product_name.lower()
        and h.get('platform') == platform
    ]
    filtered.sort(key=lambda x: x['date'])
    return filtered


def get_all_products():
    if not os.path.exists(FILE):
        return []
    try:
        with open(FILE, 'r') as f:
            history = json.load(f)
    except:
        return []

    seen = set()
    pairs = []
    for h in history:
        product  = h.get('product', '')
        platform = h.get('platform', '')
        if product and platform:
            key = (product, platform)
            if key not in seen:
                seen.add(key)
                pairs.append(key)
    return pairs