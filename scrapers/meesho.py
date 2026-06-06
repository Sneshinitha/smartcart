import requests
from bs4 import BeautifulSoup

def scrape_meesho(query):
    search_query = query.replace(" ", "%20")
    url = f"https://www.meesho.com/search?q={search_query}"

    headers = {
        "User-Agent": "Mozilla/5.0"
    }

    response = requests.get(url, headers=headers)
    soup = BeautifulSoup(response.text, "html.parser")

    products = []

    items = soup.find_all("div")

    for item in items[:10]:
        try:
            name = item.find("p").text.strip()
            price = item.find("h5").text.strip()

            products.append({
                "platform": "Meesho",
                "name": name,
                "price": price
            })

        except:
            continue

    return products


if __name__ == "__main__":
    results = scrape_meesho("nike shoes")

    for r in results:
        print(r)