"""
Generate Simulated Customer Feedback Dataset
Creates 1000+ realistic customer feedback records with various sentiments
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random
import json

# Set random seed for reproducibility
np.random.seed(42)
random.seed(42)

# Feedback templates for different sentiments
POSITIVE_FEEDBACKS = [
    "Excellent service! The {product} exceeded my expectations. Highly recommend!",
    "I'm very satisfied with my purchase. The {feature} works perfectly.",
    "Outstanding customer support. They resolved my issue in {time}.",
    "Love the {product}! It's exactly what I was looking for.",
    "Great quality and fast delivery. Will definitely order again!",
    "The {feature} is amazing. Makes my life so much easier.",
    "Impressed with the product quality. Worth every penny!",
    "Best purchase I've made this year. {product} is fantastic!",
    "Customer service team was incredibly helpful and friendly.",
    "Super happy with my order. Everything arrived perfectly packed.",
    "The {product} quality is top-notch. Highly recommended!",
    "Fantastic experience from start to finish.",
    "I'm thoroughly impressed with the {feature}. Works flawlessly!",
    "Brilliant product! Exactly as described and even better.",
    "Exceptional service. The team went above and beyond.",
    "Very pleased with the purchase. {product} is excellent quality.",
    "Great value for money. Couldn't be happier!",
    "The {feature} exceeded all my expectations. Love it!",
    "Outstanding quality and quick shipping. Five stars!",
    "Absolutely love it! Best {product} I've ever used.",
]

NEGATIVE_FEEDBACKS = [
    "Terrible experience. The {product} stopped working after {time}.",
    "Very disappointed with the quality. Not worth the price.",
    "Customer service was unhelpful and rude. Won't be buying again.",
    "The {feature} doesn't work as advertised. Waste of money.",
    "Poor quality product. Broke within {time} of use.",
    "Worst purchase ever. The {product} is completely useless.",
    "Delivery was delayed by {time}. No communication from the company.",
    "The {feature} is poorly designed and difficult to use.",
    "Received damaged product. Return process is a nightmare.",
    "Very frustrating experience. The {product} constantly malfunctions.",
    "Overpriced and underwhelming. Not what I expected at all.",
    "Customer support is non-existent. No one responds to emails.",
    "The {product} quality is subpar. Feels cheap and flimsy.",
    "Completely dissatisfied. {feature} doesn't work properly.",
    "Horrible experience. Product arrived broken and dirty.",
    "The {product} is nothing like the description. False advertising!",
    "Extremely disappointed. Won't recommend to anyone.",
    "Awful service. Had to wait {time} for a response.",
    "Product stopped working after {time}. No refund offered.",
    "Very poor quality. The {feature} is practically unusable.",
]

NEUTRAL_FEEDBACKS = [
    "The {product} is okay. Nothing special but does the job.",
    "Average experience. The {feature} works but could be better.",
    "Product is as described. No complaints, no praises.",
    "It's fine. Not great, not terrible. Just average.",
    "The {product} meets basic expectations. Nothing more.",
    "Delivery took {time} which is acceptable.",
    "The {feature} is functional but not impressive.",
    "Decent product for the price. Has its pros and cons.",
    "It works as intended. No major issues so far.",
    "Standard quality. Similar to other {product} in the market.",
    "The {product} is acceptable. Does what it's supposed to do.",
    "Average customer service. Got my issue resolved eventually.",
    "It's an okay product. Some features work better than others.",
    "The {feature} is adequate for my needs.",
    "No strong feelings either way. It's just a {product}.",
    "Product quality is moderate. Neither good nor bad.",
    "Received the order in {time}. Everything was in order.",
    "The {product} is functional. Nothing to write home about.",
    "Satisfactory experience overall. Could be improved.",
    "It's a decent {product}. Does the job reasonably well.",
]

# Product and feature options
PRODUCTS = [
    "laptop", "smartphone", "headphones", "tablet", "smartwatch",
    "camera", "speaker", "monitor", "keyboard", "mouse",
    "router", "charger", "case", "stand", "adapter",
    "software subscription", "cloud service", "app", "warranty plan"
]

FEATURES = [
    "battery life", "user interface", "design", "build quality", "performance",
    "camera quality", "sound quality", "connectivity", "screen", "app integration",
    "customer portal", "checkout process", "search function", "mobile app",
    "payment system", "notification system", "dashboard", "reporting feature"
]

TIME_PERIODS = [
    "2 days", "a week", "3 weeks", "a month", "2 months", "3 hours",
    "24 hours", "5 days", "10 days", "2 weeks", "6 weeks"
]

SOURCES = ["email", "chat", "social_media", "survey", "review_site"]

def generate_feedback_text(sentiment):
    """Generate realistic feedback text based on sentiment"""
    if sentiment == "Positive":
        template = random.choice(POSITIVE_FEEDBACKS)
    elif sentiment == "Negative":
        template = random.choice(NEGATIVE_FEEDBACKS)
    else:  # Neutral
        template = random.choice(NEUTRAL_FEEDBACKS)

    # Fill in the template
    text = template.format(
        product=random.choice(PRODUCTS),
        feature=random.choice(FEATURES),
        time=random.choice(TIME_PERIODS)
    )

    return text

def add_noise_to_text(text, noise_prob=0.15):
    """Add realistic noise to some texts (typos, extra spaces, special chars)"""
    if random.random() > noise_prob:
        return text

    noise_types = [
        lambda t: t + "!!!",
        lambda t: t.upper(),
        lambda t: t + " " * random.randint(2, 5),
        lambda t: "  " + t,
        lambda t: t + " 😊" if "love" in t.lower() or "great" in t.lower() else t,
        lambda t: t + " 😞" if "disappointed" in t.lower() or "terrible" in t.lower() else t,
        lambda t: t.replace(".", "..."),
        lambda t: t + " #CustomerService #Feedback",
    ]

    return random.choice(noise_types)(text)

def generate_customer_feedback_dataset(n_records=1200):
    """Generate comprehensive customer feedback dataset"""

    data = []
    start_date = datetime(2024, 1, 1)

    # Distribution: 40% positive, 35% negative, 25% neutral
    sentiments = (
        ["Positive"] * int(n_records * 0.40) +
        ["Negative"] * int(n_records * 0.35) +
        ["Neutral"] * int(n_records * 0.25)
    )
    random.shuffle(sentiments)

    for i in range(n_records):
        # Generate timestamp
        days_offset = random.randint(0, 300)
        timestamp = start_date + timedelta(days=days_offset,
                                          hours=random.randint(0, 23),
                                          minutes=random.randint(0, 59))

        sentiment = sentiments[i]
        feedback_text = generate_feedback_text(sentiment)

        # Add noise to some texts
        feedback_text = add_noise_to_text(feedback_text)

        # Generate customer satisfaction score (1-10)
        if sentiment == "Positive":
            satisfaction_score = random.randint(8, 10)
        elif sentiment == "Negative":
            satisfaction_score = random.randint(1, 4)
        else:
            satisfaction_score = random.randint(5, 7)

        record = {
            "feedback_id": f"FB{str(i+1).zfill(5)}",
            "timestamp": timestamp.strftime("%Y-%m-%d %H:%M:%S"),
            "source": random.choice(SOURCES),
            "feedback_text": feedback_text,
            "sentiment": sentiment,
            "satisfaction_score": satisfaction_score,
            "customer_id": f"CUST{random.randint(1000, 9999)}",
            "product_category": random.choice(["Electronics", "Software", "Service", "Accessories"]),
        }

        data.append(record)

    # Introduce some duplicates (realistic scenario)
    n_duplicates = int(n_records * 0.03)  # 3% duplicates
    for _ in range(n_duplicates):
        data.append(random.choice(data[:n_records]).copy())

    # Introduce some missing values
    df = pd.DataFrame(data)

    # Randomly set some satisfaction scores to NaN
    missing_indices = np.random.choice(df.index, size=int(len(df) * 0.05), replace=False)
    df.loc[missing_indices, 'satisfaction_score'] = np.nan

    # Randomly set some sentiments to empty string
    missing_sentiment = np.random.choice(df.index, size=int(len(df) * 0.02), replace=False)
    df.loc[missing_sentiment, 'sentiment'] = ''

    return df

def main():
    """Generate and save the dataset"""
    print("Generating customer feedback dataset...")

    # Generate dataset with 1200+ records
    df = generate_customer_feedback_dataset(n_records=1200)

    print(f"\nDataset generated with {len(df)} records")
    print(f"\nDataset shape: {df.shape}")
    print(f"\nColumn names: {df.columns.tolist()}")
    print(f"\nSentiment distribution:\n{df['sentiment'].value_counts()}")
    print(f"\nSource distribution:\n{df['source'].value_counts()}")
    print(f"\nMissing values:\n{df.isnull().sum()}")
    print(f"\nDuplicate records: {df.duplicated().sum()}")

    # Save as CSV
    csv_path = "data/raw_customer_feedback.csv"
    df.to_csv(csv_path, index=False)
    print(f"\n✓ Dataset saved to {csv_path}")

    # Save as JSON as well
    json_path = "data/raw_customer_feedback.json"
    df.to_json(json_path, orient='records', indent=2)
    print(f"✓ Dataset also saved to {json_path}")

    # Display sample records
    print("\n" + "="*80)
    print("SAMPLE RECORDS:")
    print("="*80)
    print(df.head(10).to_string())

    return df

if __name__ == "__main__":
    df = main()
