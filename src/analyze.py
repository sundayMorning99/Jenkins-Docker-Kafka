import os
import glob
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime
from confluent_kafka import Producer
import json

IMG_DIR = "./images"
os.makedirs(IMG_DIR, exist_ok=True)

# import csv file. 
csv_files = glob.glob("../data/*.csv")
if not csv_files:
    raise FileNotFoundError("No CSV files found in data/ folder")
DATA_PATH = max(csv_files, key=os.path.getctime)
print(f"Using dataset: {DATA_PATH}")

df = pd.read_csv(DATA_PATH)
print(f"Loaded {len(df)} countries")
print(f"Columns: {df.columns.tolist()}")

# Make column names more standardized. (different years have different column names)
happiness_col = None
for col in df.columns:
    if 'happiness' in col.lower() and 'score' in col.lower():
        happiness_col = col
        break
    elif col.lower() in ['ladder score', 'life ladder']:
        happiness_col = col
        break

if not happiness_col:
    # Fallback to common column names by year
    possible_cols = ['Happiness Score', 'Score', 'Ladder score', 'Life Ladder']
    for col in possible_cols:
        if col in df.columns:
            happiness_col = col
            break

if not happiness_col:
    raise ValueError(f"Could not find happiness score column. Available columns: {df.columns.tolist()}")

df['Happiness_Score'] = df[happiness_col]

# Find country column
country_col = None
for col in df.columns:
    if 'country' in col.lower():
        country_col = col
        break

if not country_col:
    country_col = df.columns[0]  # Fallback to first column

df['Country'] = df[country_col]

# Visualize the data
plt.figure(figsize=(12, 6))
top_10 = df.nlargest(10, 'Happiness_Score')
plt.barh(top_10['Country'], top_10['Happiness_Score'])
plt.xlabel('Happiness Score')
plt.title('Top 10 Happiest Countries')
plt.tight_layout()
plt.savefig(f"{IMG_DIR}/top_10_countries.png", dpi=150)
print(f"Saved visualization to {IMG_DIR}/top_10_countries.png")

# Kafka config
def stream_stats():
    try:
        producer = Producer({'bootstrap.servers': 'kafka:9092'})
        stats = {
            'timestamp': datetime.now().isoformat(),
            'total_countries': len(df),
            'avg_happiness': float(df['Happiness_Score'].mean()),
            'top_country': df.nlargest(1, 'Happiness_Score')['Country'].iloc[0]
        }
        producer.produce('happiness-stats', json.dumps(stats).encode('utf-8'))
        producer.flush()
        print("Streamed stats to Kafka")
        print(f"Stats: {stats}")
    except Exception as e:
        print(f"Warning: Could not stream to Kafka: {e}")

stream_stats()

print("\n✅ Analysis complete!")