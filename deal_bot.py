"""AI deal bot: finds good online deals for a product in India.

Setup:
    1. Get an API key from serpapi.com
    2. python -m pip install requests
    3. ollama pull llama3.2
    4. python deal_bot.py
"""
import os
from statistics import median

import requests

MODEL = "llama3.2"


def search(product, api_key):
    """Get live shopping listings."""
    r = requests.get("https://serpapi.com/search.json", params={
        "engine": "google_shopping", "q": product,
        "gl": "in", "hl": "en", "api_key": api_key}, timeout=60)
    r.raise_for_status()
    return r.json().get("shopping_results", [])


def best_deals(results, product, budget=0):
    """Remove bad matches, then rank by price and rating."""
    words = product.lower().split()
    items = [
        x for x in results
        if (x.get("extracted_price") or 0) > 0
        and not x.get("second_hand_condition")
        and not x.get("installment")
        and all(w in x.get("title", "").lower() for w in words)
    ]
    if not items:
        return []

    # Very cheap listings are usually accessories (cases, cables)
    middle = median(x["extracted_price"] for x in items)
    items = [x for x in items if x["extracted_price"] >= middle * 0.4]
    if budget:
        items = [x for x in items if x["extracted_price"] <= budget]
    if not items:
        return []

    cheapest = min(x["extracted_price"] for x in items)

    def score(x):
        price_score = cheapest / x["extracted_price"]
        rating_score = (x.get("rating") or 3) / 5
        return 0.7 * price_score + 0.3 * rating_score

    return sorted(items, key=score, reverse=True)[:5]


def ai_advice(product, deals):
    """Ask the local AI model to explain which one to pick."""
    listing = "\n".join(
        f"{i}. {d['title']} | {d.get('source')} | Rs {d['extracted_price']} | "
        f"rating {d.get('rating', 'none')}" for i, d in enumerate(deals, 1))
    prompt = (f"A buyer wants: {product}. From this list only, say which number "
              f"to pick and why, in 3 short lines.\n{listing}")
    r = requests.post("http://localhost:11434/api/generate",
                      json={"model": MODEL, "prompt": prompt, "stream": False},
                      timeout=300)
    r.raise_for_status()
    return r.json()["response"]


def main():
    api_key = os.getenv("SERPAPI_KEY") or input("SerpApi key: ").strip()
    print("Deal Bot ready. Type 'exit' to stop.")

    while True:
        product = input("\nProduct name: ").strip()
        if product.lower() == "exit":
            break
        if not product:
            continue
        try:
            budget = float(input("Max budget in Rs (Enter to skip): ") or 0)
            deals = best_deals(search(product, api_key), product, budget)
        except ValueError:
            print("Enter the budget as a plain number.")
            continue
        except requests.RequestException as error:
            # Don't print the full error: it can contain your API key
            status = getattr(error.response, "status_code", "no connection")
            print(f"Search failed ({status}). Check your key and internet.")
            continue

        if not deals:
            print("No matching deals. Try a shorter name or a higher budget.")
            continue

        for i, d in enumerate(deals, 1):
            print(f"\n{i}. {d['title']}")
            print(f"   Rs {d['extracted_price']:,.0f} at {d.get('source', '?')}"
                  f" | rating {d.get('rating', 'none')}")
            print(f"   {d.get('product_link') or d.get('link', '')}")

        try:
            print("\nAI advice:\n" + ai_advice(product, deals))
        except requests.RequestException:
            print("\n(AI advice unavailable. Is Ollama running?)")


if __name__ == "__main__":
    main()
