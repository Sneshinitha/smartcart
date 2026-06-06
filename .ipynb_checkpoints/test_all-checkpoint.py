# test_all.py  — Test all 4 scrapers at once
from scrapers.flipkart import scrape_flipkart
from scrapers.meesho   import scrape_meesho
from scrapers.myntra   import scrape_myntra
from scrapers.snapdeal import scrape_snapdeal

def test_all(query="nike shoes"):
    print(f"\n{'='*50}")
    print(f"Searching for: {query}")
    print(f"{'='*50}\n")

    all_results = []

    # Test Flipkart
    print("--- Testing Flipkart ---")
    fk = scrape_flipkart(query)
    all_results.extend(fk)

    # Test Snapdeal
    print("\n--- Testing Snapdeal ---")
    sd = scrape_snapdeal(query)
    all_results.extend(sd)

    # Test Meesho
    print("\n--- Testing Meesho ---")
    ms = scrape_meesho(query)
    all_results.extend(ms)

    # Test Myntra (slower because it uses real browser)
    print("\n--- Testing Myntra (takes 15 secs) ---")
    mn = scrape_myntra(query)
    all_results.extend(mn)

    # Summary
    print(f"\n{'='*50}")
    print(f"TOTAL: Found {len(all_results)} products across all platforms")
    print(f"  Flipkart:  {len(fk)}")
    print(f"  Snapdeal:  {len(sd)}")
    print(f"  Meesho:    {len(ms)}")
    print(f"  Myntra:    {len(mn)}")
    print(f"{'='*50}")

    # Show top 5 cheapest
    valid = [p for p in all_results if p.get('price_clean')]
    valid.sort(key=lambda x: x['price_clean'])
    print("\nTop 5 Cheapest Results:")
    for p in valid[:5]:
        print(f"  {p['platform']:10} | ₹{p['price_clean']:,} | {p['name'][:40]}")

if __name__ == '__main__':
    test_all("nike shoes")