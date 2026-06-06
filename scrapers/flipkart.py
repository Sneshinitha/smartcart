import requests
from bs4 import BeautifulSoup

def scrape_flipkart(query):
    # Format the search URL
    search_query = query.replace(' ', '+')
    url = f"https://www.flipkart.com/search?q={search_query}"
    
    # This header makes us look like a real browser
    # Without this, Flipkart will block us
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
    }
    
    # Download the webpage
    response = requests.get(url, headers=headers)
    
    # Parse the HTML
    soup = BeautifulSoup(response.text, 'html.parser')
    
    products = []
    
    # Find all product cards on the page
    items = soup.find_all('div', {'class': '_1AtVbE'})
    
    for item in items[:10]:  # Get top 10 results only
        try:
            name  = item.find('div', {'class': '_4rR01T'}).text
            price = item.find('div', {'class': '_30jeq3'}).text
            rating = item.find('div', {'class': '_3LWZlK'}).text
            link  = 'https://www.flipkart.com' + item.find('a')['href']
            
            products.append({
                'platform': 'Flipkart',
                'name':     name,
                'price':    price,
                'rating':   rating,
                'link':     link
            })
        except:
            # If any field is missing, skip that product
            continue
    
    return products

# This block runs only when you test this file directly
if __name__ == '__main__':
    results = scrape_flipkart('nike shoes')
    for r in results:
        print(r['name'], '|', r['price'], '|', r['rating'])