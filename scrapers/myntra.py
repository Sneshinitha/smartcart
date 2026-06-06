import requests
from bs4 import BeautifulSoup

def scrape_myntra(query):
    search_query = query.replace(' ', '%20')
    url = f"https://www.myntra.com/{search_query}"

    headers = {
        "User-Agent": "Mozilla/5.0"
    }

    response = requests.get(url, headers=headers)
    soup = BeautifulSoup(response.text, "html.parser")

    products = []

    items = soup.find_all("li", class_="product-base")

    for item in items[:10]:
        try:
            name = item.find("h4", class_="product-product").text.strip()
            brand = item.find("h3", class_="product-brand").text.strip()
            price = item.find("span", class_="product-discountedPrice").text.strip()

            products.append({
                "platform": "Myntra",
                "name": f"{brand} {name}",
                "price": price
            })

        except:
            continue

    return products


if __name__ == "__main__":
    results = scrape_myntra("nike shoes")

    for r in results:
        print(r)