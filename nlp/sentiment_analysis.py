"""
SmartShop AI — NLP Phase 6: Sentiment Analysis
===============================================
Uses NLTK VADER sentiment analyzer to compute sentiment scores (-1 to +1)
and sentiment labels (Positive, Neutral, Negative) for all product reviews.
Stores updated scores in SQLite database.
"""

import os
import sqlite3
import pandas as pd
import nltk
from nltk.sentiment.vader import SentimentIntensityAnalyzer

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
BASE_DIR = os.path.dirname(SCRIPT_DIR)
DB_PATH = os.path.join(BASE_DIR, "database", "smartshop.db")

# Download VADER lexicon if not already downloaded
try:
    nltk.data.find('sentiment/vader_lexicon.zip')
except LookupError:
    nltk.download('vader_lexicon', quiet=True)

def run_sentiment_analysis():
    print("=" * 60)
    print("  Phase 6 — NLP Pipeline: VADER Sentiment Analysis")
    print("=" * 60)

    print(f"📖 Loading reviews from SQLite database: {DB_PATH}...")
    conn = sqlite3.connect(DB_PATH)
    reviews_df = pd.read_sql_query("SELECT * FROM reviews", conn)

    print(f"  Loaded {len(reviews_df):,} reviews.")

    sia = SentimentIntensityAnalyzer()

    print("⚡ Computing sentiment scores...")

    def get_sentiment(row):
        text = str(row['review_title']) + ". " + str(row['review_text'])
        scores = sia.polarity_scores(text)
        compound = scores['compound']
        if compound >= 0.05:
            label = "Positive"
        elif compound <= -0.05:
            label = "Negative"
        else:
            label = "Neutral"
        return compound, label

    res = reviews_df.apply(get_sentiment, axis=1)
    reviews_df['sentiment_score'] = [r[0] for r in res]
    reviews_df['sentiment_label'] = [r[1] for r in res]

    print("💾 Updating `reviews` table in SQLite database...")
    reviews_df.to_sql("reviews", conn, if_exists="replace", index=False)
    conn.commit()
    conn.close()

    print(f"\n📊 Sentiment Distribution:")
    print(reviews_df['sentiment_label'].value_counts().to_string())
    print(f"\n✅ Sentiment Analysis completed successfully!")
    print(f"{'=' * 60}\n")
    return reviews_df

if __name__ == "__main__":
    run_sentiment_analysis()
