from gnews import GNews
import pandas as pd

# -----------------------------
# Configuration
# -----------------------------

STOCKS = [
    "Reliance Industries"
]

TRUSTED_SOURCES = {
    "Reuters",
    "The Economic Times",
    "Business Standard",
    "Moneycontrol.com",
    "Mint"
}

START_DATE = (2025, 6, 15)
END_DATE = (2025, 6, 21)

# -----------------------------
# Google News
# -----------------------------

google_news = GNews(
    start_date=START_DATE,
    end_date=END_DATE,
    max_results=50
)

results = []

# -----------------------------
# Fetch News
# -----------------------------

for stock in STOCKS:

    print(f"\nSearching for {stock}...")

    try:
        news = google_news.get_news(stock)

        found = False

        for article in news:

            publisher = article.get("publisher", {}).get("title", "")

            if publisher in TRUSTED_SOURCES:

                headline = article.get("title", "")
                published_date = article.get("published date", "")

                print(f"✓ {publisher}")
                print(headline)

                results.append({
                    "stock": stock,
                    "source": publisher,
                    "date": published_date,
                    "headline": headline
                })

                found = True
                break

        if not found:
            print("✗ No trusted article found")

            results.append({
                "stock": stock,
                "source": None,
                "date": None,
                "headline": None
            })

    except Exception as e:
        print(f"Error: {e}")

# -----------------------------
# Save Results
# -----------------------------

df = pd.DataFrame(results)

print("\n")
print(df)

df.to_csv("weekly_headlines.csv", index=False)

print("\nSaved to weekly_headlines.csv")