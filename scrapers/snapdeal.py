import requests
from bs4 import BeautifulSoup

def scrape_snapdeal(query):
    search_query = query.replace(' ', '%20')
    url = f"https://www.snapdeal.com/search?keyword={search_query}"
    
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'
    }
    
    response = requests.get(url, headers=headers, timeout=10)
    soup = BeautifulSoup(response.text, 'html.parser')
    
    products = []
    items = soup.find_all('div', {'class': 'product-tuple-listing'})
    
    for item in items[:10]:
        try:
            name   = item.find('p', {'class': 'product-title'}).text.strip()
            price  = item.find('span', {'class': 'lfloat product-price'}).text.strip()
            rating = item.find('div', {'class': 'filled-stars'})
            rating = rating['style'].replace('width:', '').replace('%','').strip() if rating else 'N/A'
            link   = item.find('a', {'class': 'dp-widget-link'})['href']
            
            products.append({
                'platform': 'Snapdeal',
                'name':     name,
                'price':    price,
                'rating':   rating,
                'link':     link
            })
        except:
            continue
    
    return products

if __name__ == '__main__':
    results = scrape_snapdeal('nike shoes')
    for r in results:
        print(r['name'], '|', r['price'])