def clean_price(price_text):
    # Remove all currency symbols, commas, spaces
    # ₹2,499  →  2499.0
    price_text = str(price_text)
    for symbol in ['₹', 'Rs.', 'Rs', ',', ' ']:
        price_text = price_text.replace(symbol, '')
    try:
        return float(price_text.strip())
    except:
        return None   # return nothing if conversion fails

def clean_rating(rating_text):
    # Convert '4.3' or '4.3/5' to just 4.3
    try:
        return float(str(rating_text).split('/')[0].strip())
    except:
        return None

def normalize(product):
    # Add clean numeric versions alongside original text
    product['price_clean']  = clean_price(product.get('price', ''))
    product['rating_clean'] = clean_rating(product.get('rating', ''))
    return product