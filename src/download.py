import os
import kaggle

DATA_DIR = "../data"
os.makedirs(DATA_DIR, exist_ok=True)

def download():
    print("Downloading World Happiness Report from Kaggle...")
    kaggle.api.dataset_download_files(
        "unsdsn/world-happiness", path=DATA_DIR, unzip=True
    )
    csv_files = [f for f in os.listdir(DATA_DIR) if f.endswith('.csv')]
    print(f"Downloaded: {csv_files}")
    return os.path.join(DATA_DIR, "2023.csv")

if __name__ == "__main__":
    download()

