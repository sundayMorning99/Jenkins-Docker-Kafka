import os
import glob
import pandas as pd 
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np
from scipy import stats
from datetime import datetime
from confluent_kafka import Producer
import json

sns.set_style("whitegrid")
plt.rcParams['figure.figsize'] = (12,6)
plt.rcParams['font.size'] = 10

# Config
IMG_DIR = "./images"
os.makedirs(IMG_DIR, exist_ok=True)

csv_files =glob.glob("./data/*.csv")
if not csv_files:
    raise FileNotFoundError("No CSV files found in data/ folder")
DATA_PATH = max(csv_files, key=os.path.getctime)
print(f"Using dataset: {DATA_PATH}")

# Loading data
df = pd.read_csv(DATA_PATH)
print(f"\n{'='*60}")
print(f"DATASET OVERVIEW")
print(f"{'='*60}")
print(f"Total countries: {len(df)}")
print(f"Columns: {df.columns.tolist()}")

# Nomalize column names
happiness_col = None
for col in df.columns:
    if 'happiness' in col.lower() and 'score' in col.lower():
        happiness_col = col
        break
    elif 'score' in col.lower() and col.lower() in ['score', 'ladder score', 'life ladder']:
        happiness_col = col
        break

if not happiness_col:
    possible_cols = ['Happiness Score', 'Score', 'Ladder score', 'Life Ladder']
    for col in possible_cols:
        if col in df.columns:
            happiness_col = col
            break

country_col = None
for col in df.columns:
    if 'country' in col.lower():
        country_col = col
        break

if not country_col:
    country_col = df.columns[0]

# Making a new column by copying data from the existing column. 
df['Happiness_Score'] = df[happiness_col]
df['Country'] = df[country_col]


# Descriptive Statistics
print(f"\n{'='*60}")
print(f"DESCRIPTIVE STATISTICS")
print(f"{'='*60}")
print(f"\nHappiness Score Statistics")
print(f" Mean: {df['Happiness_Score'].mean():.3f}")
print(f" Median: {df['Happiness_Score'].median():.3f}")
print(f" Std Dev: {df['Happiness_Score'].std():.3f}")
print(f" Min: {df['Happiness_Score'].min():.3f} ({df.loc[df['Happiness_Score'].idxmin(), 'Country']})")
print(f" Max: {df['Happiness_Score'].max():.3f} ({df.loc[df['Happiness_Score'].idxmax(),'Country']})")
print(f" Range: {df['Happiness_Score'].max() - df['Happiness_Score'].min():.3f}")

# Quartiles
q1 = df['Happiness_Score'].quantile(0.25)
q2 = df['Happiness_Score'].quantile(0.5)
q3 = df['Happiness_Score'].quantile(0.75)
print(f"\nQuartiles:")
print(f" Q1 (25%): {q1:.3f}")
print(f" Q2 (50%): {q2:.3f}")
print(f" Q3 (75%): {q3:.3f}")
print(f" IQR: {q3 - q1:.3f}") # IQR shows the middle 50% of data. Q2 is average. 

# Bar Chart
# study note: df.nsmallest(1, column_name) is similar to df.loc[column_name].idxmin(), but not the same
# df.nsmllest returns datafrome(a table with 1 row) and df.loc[] returns a Series(a single row)
# df.nsmallest returns only one tied row and df.loc[] returns the first occurrence of the minimum value.
plt.figure(figsize=(12,6))
top_10 = df.nlargest(10, 'Happiness_Score')
colors = plt.cm.viridis(np.linspace(0.3, 0.9, 10))
plt.barh(top_10['Country'], top_10['Happiness_Score'], color=colors)
plt.xlabel('Happiness Score', fontsize=12, fontweight='bold')
plt.title('Top 10 Happiest Countries', fontsize=14, fontweight='bold', pad=20)
plt.xlim(0, df['Happiness_Score'].max() * 1.1)
for i, v in enumerate(top_10['Happiness_Score']):
    plt.text(v + 0.1, i, f'{v:.2f}', va='center', fontweight='bold')
plt.tight_layout()
plt.savefig(f"{IMG_DIR}/1_top_10_bar.png", dpi=150, bbox_inches='tight')
print(f"\n Saved: 1_top_10_bar.png")
plt.close()


plt.figure(figsize=(12,6))
bottom_10 = df.nsmallest(10, 'Happiness_Score')
colors=plt.cm.Reds(np.linspace(0.3, 0.9, 10))
plt.barh(bottom_10['Country'], bottom_10['Happiness_Score'], color=colors)
plt.xlabel('Happiness Score', fontsize=12, fontweight='bold')
plt.title('Bottom 10 Least Happy Countries', fontsize=14, fontweight='bold', pad=20)
for i, v in enumerate(bottom_10['Happiness_Score']):
    plt.text(v + 0.05, i, f'{v:.2f}', va='center', fontweight='bold')
plt.tight_layout()
plt.savefig(f"{IMG_DIR}/2_bottom_10_bar.png", dpi=150, bbox_inches='tight')
plt.close()


# Histogram
plt.figure(figsize=(12,6))

# alpha sets transparency: 1.0 means fully opague, 0.0 means fully transparent
plt.hist(df['Happiness_Score'], bins=30, color='skyblue', edgecolor='black', alpha=0.7)

# axvline draws a vertical line across the axes of a Matplotlib plot. use axhline for horizontal line. 
# We're drawing the line to represent a reference (mean and median)
plt.axvline(df['Happiness_Score'].mean(), color='red', linestyle='--', linewidth=2, label=f'mean: {df["Happiness_Score"].mean():.2f}')
plt.axvline(df['Happiness_Score'].median(), color='green', linestyle='--', linewidth=2, label=f'Median: {df["Happiness_Score"].median():.2f}')
plt.xlabel('Happiness Score', fontsize=12, fontweight='bold')
plt.ylabel('Number of Countries', fontsize=12, fontweight='bold')
plt.title('Distribution of Happiness Score', fontsize=12, fontweight='bold', pad=20)
plt.legend()
plt.grid(axis='y', alpha=0.3)
plt.tight_layout()
plt.savefig(f"{IMG_DIR}/3_histogram.png", dpi=150, bbox_inches='tight')
plt.close()

# Box Plot
plt.figure(figsize=(12,6))
box = plt.boxplot([df['Happiness_Score']], vert=False, patch_artist=True, 
                  tick_labels=['All Countries'], 
                  boxprops=dict(facecolor='lightblue', color='black'),
                  medianprops=dict(color='red', linewidth=2),
                  whiskerprops=dict(color='black', linewidth=1.5),
                  capprops=dict(color='black', linewidth=1.5)) 
plt.xlabel('Happiness Score', fontsize=12, fontweight='bold')
plt.title('Box Plot: Happiness Score Distribution', fontsize=14, fontweight='bold', pad=20)
plt.grid(axis='x', alpha=0.3)
plt.tight_layout()
plt.savefig(f"{IMG_DIR}/4_boxplot.png", dpi=150, bbox_inches='tight')
print(f"Saved: 4_boxplot.png")
plt.close()

# Pie Chart
def categorize_happiness(score):
    if score >= 7.0:
        return 'Very Happy (>= 7.0)'
    elif score > 6.0:
        return 'Happy (6.0 - 6.9)'
    elif score > 5.0:
        return 'Moderate (5.0 - 5.9)'
    elif score > 4.0:
        return 'Low (4.0 - 4.9)'
    else:
        return 'Very Low (<4.0)'

df['Category'] = df['Happiness_Score'].apply(categorize_happiness)
category_counts = df['Category'].value_counts()

plt.figure(figsize = (10, 8))
colors_pie = ['#2ecc71', '#3498db', '#f39c12', '#e74c3c', '#95a5a6']
plt.pie(category_counts.values, labels=category_counts.index, autopct='%1.1f%%',
        startangle=90, colors=colors_pie, textprops={'fontsize': 11, 'fontweight': 'bold'})
plt.title('Distribution of Countries by Happiness Category', fontsize=14, fontweight='bold', pad=20)
plt.axis('equal')
plt.tight_layout()
plt.savefig(f"{IMG_DIR}/5_pie_chart.png", dpi=150, bbox_inches='tight')
print(f"✓ Saved: 5_pie_chart.png")
plt.close()

print(f"\nHappiness Categories:")
for cat, count in category_counts.items():
    print(f"  {cat}: {count} countries ({count/len(df)*100:.1f}%)")

# Scatter Plot
gdp_col = None
for col in df.columns:
    if 'gdp' in col.lower() or 'economy' in col.lower():
        gdp_col = col
        break

if gdp_col and df[gdp_col].notna().sum() > 10:
    plt.figure(figsize=(12, 7))
    plt.scatter(df[gdp_col], df['Happiness_Score'], alpha=0.6, s=80, c=df['Happiness_Score'], 
                cmap='viridis', edgecolors='black', linewidth=0.5)
    
   
    z = np.polyfit(df[gdp_col].dropna(), df.loc[df[gdp_col].notna(), 'Happiness_Score'], 1)
    p = np.poly1d(z)
    plt.plot(df[gdp_col].sort_values(), p(df[gdp_col].sort_values()), 
             "r--", linewidth=2, label=f'Trend: y={z[0]:.2f}x+{z[1]:.2f}')
    

    corr = df[[gdp_col, 'Happiness_Score']].corr().iloc[0, 1]
    
    plt.xlabel(gdp_col, fontsize=12, fontweight='bold')
    plt.ylabel('Happiness Score', fontsize=12, fontweight='bold')
    plt.title(f'GDP vs Happiness Score (Correlation: {corr:.3f})', 
              fontsize=14, fontweight='bold', pad=20)
    plt.colorbar(label='Happiness Score')
    plt.legend()
    plt.grid(alpha=0.3)
    plt.tight_layout()
    plt.savefig(f"{IMG_DIR}/6_scatter_gdp.png", dpi=150, bbox_inches='tight')
    print(f"Saved: 6_scatter_gdp.png")
    plt.close()
    
    print(f"\nCorrelation Analysis:")
    print(f"  GDP vs Happiness: {corr:.3f}")

# Correlation HeatMap
numeric_cols = df.select_dtypes(include=[np.number]).columns
if len(numeric_cols) > 2:
    plt.figure(figsize=(12, 10))
    correlation_matrix = df[numeric_cols].corr()
    sns.heatmap(correlation_matrix, annot=True, fmt='.2f', cmap='coolwarm', 
                center=0, square=True, linewidths=1, cbar_kws={"shrink": 0.8})
    plt.title('Correlation Heatmap: All Variables', fontsize=14, fontweight='bold', pad=20)
    plt.tight_layout()
    plt.savefig(f"{IMG_DIR}/7_heatmap.png", dpi=150, bbox_inches='tight')
    print(f"Saved: 7_heatmap.png")
    plt.close()

# Violin Plot
if len(category_counts) > 1:
    plt.figure(figsize=(12, 6))
    df_sorted = df.sort_values('Category')
    sns.violinplot(data=df_sorted, y='Category', x='Happiness_Score', 
                   palette='Set2', inner='box')
    plt.xlabel('Happiness Score', fontsize=12, fontweight='bold')
    plt.ylabel('Category', fontsize=12, fontweight='bold')
    plt.title('Violin Plot: Happiness Distribution by Category', 
              fontsize=14, fontweight='bold', pad=20)
    plt.grid(axis='x', alpha=0.3)
    plt.tight_layout()
    plt.savefig(f"{IMG_DIR}/8_violin_plot.png", dpi=150, bbox_inches='tight')
    print(f"Saved: 8_violin_plot.png")
    plt.close()

# Line Plot
selected_countries = []
if 'United States' in df['Country'].values or 'United States of America' in df['Country'].values:
    selected_countries.append('United States' if 'United States' in df['Country'].values else 'United States of America')
if 'China' in df['Country'].values:
    selected_countries.append('China')
if 'India' in df['Country'].values:
    selected_countries.append('India')
if 'Brazil' in df['Country'].values:
    selected_countries.append('Brazil')
if 'Germany' in df['Country'].values:
    selected_countries.append('Germany')

if selected_countries:
    plt.figure(figsize=(10, 6))
    selected_df = df[df['Country'].isin(selected_countries)].sort_values('Happiness_Score', ascending=False)
    plt.plot(selected_df['Country'], selected_df['Happiness_Score'], marker='o', 
             linewidth=2, markersize=10, color='steelblue')
    plt.xlabel('Country', fontsize=12, fontweight='bold')
    plt.ylabel('Happiness Score', fontsize=12, fontweight='bold')
    plt.title('Happiness Scores: Selected Major Countries', fontsize=14, fontweight='bold', pad=20)
    plt.xticks(rotation=45, ha='right')
    plt.grid(alpha=0.3)
    plt.tight_layout()
    plt.savefig(f"{IMG_DIR}/9_selected_countries.png", dpi=150, bbox_inches='tight')
    print(f"Saved: 9_selected_countries.png")
    plt.close()

# Summary Statistics
print(f"\n{'='*60}")
print(f"SUMMARY REPORT")
print(f"{'='*60}")
print(f"\nTop 5 Happiest Countries:")
for i, row in df.nlargest(5, 'Happiness_Score').iterrows():
    print(f"  {row['Country']}: {row['Happiness_Score']:.3f}")

print(f"\nBottom 5 Least Happy Countries:")
for i, row in df.nsmallest(5, 'Happiness_Score').iterrows():
    print(f"  {row['Country']}: {row['Happiness_Score']:.3f}")

print(f"\n{'='*60}")
print(f"Analysis Complete! Generated {len([f for f in os.listdir(IMG_DIR) if f.endswith('.png')])} visualizations")
print(f"{'='*60}\n")

# Kafka config
def stream_to_kafka():
    """Stream comprehensive statistics to Kafka"""
    try:
        producer = Producer({'bootstrap.servers': 'kafka:9092'})
        
        # Prepare comprehensive stats
        stats = {
            'timestamp': datetime.now().isoformat(),
            'dataset': os.path.basename(DATA_PATH),
            'total_countries': int(len(df)),
            'happiness_stats': {
                'mean': float(df['Happiness_Score'].mean()),
                'median': float(df['Happiness_Score'].median()),
                'std_dev': float(df['Happiness_Score'].std()),
                'min': float(df['Happiness_Score'].min()),
                'max': float(df['Happiness_Score'].max()),
                'range': float(df['Happiness_Score'].max() - df['Happiness_Score'].min())
            },
            'top_5_countries': [
                {
                    'country': row['Country'],
                    'score': float(row['Happiness_Score'])
                }
                for _, row in df.nlargest(5, 'Happiness_Score').iterrows()
            ],
            'bottom_5_countries': [
                {
                    'country': row['Country'],
                    'score': float(row['Happiness_Score'])
                }
                for _, row in df.nsmallest(5, 'Happiness_Score').iterrows()
            ],
            'categories': {
                cat: int(count) 
                for cat, count in df['Category'].value_counts().items()
            },
            'visualizations_generated': len([f for f in os.listdir(IMG_DIR) if f.endswith('.png')])
        }
        
        # Stream to Kafka
        producer.produce('happiness-stats', json.dumps(stats).encode('utf-8'))
        producer.flush()
        
        print(f"\n{'='*60}")
        print(f"KAFKA STREAMING")
        print(f"{'='*60}")
        print(f"Successfully streamed statistics to Kafka topic: 'happiness-stats'")
        print(f"Countries analyzed: {stats['total_countries']}")
        print(f"Average happiness: {stats['happiness_stats']['mean']:.3f}")
        print(f"Top country: {stats['top_5_countries'][0]['country']} ({stats['top_5_countries'][0]['score']:.3f})")
        print(f"{'='*60}\n")
        
        return stats
        
    except Exception as e:
        print(f"\nWarning: Could not stream to Kafka: {e}")
        print(f"   (This is normal if Kafka is not running)\n")
        return None

# Stream statistics to Kafka
stream_to_kafka()
