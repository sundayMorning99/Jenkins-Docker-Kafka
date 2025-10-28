# World Happiness Dashboard – Docker + Jenkins + Kafka

Downloads **World Happiness Report** from Kaggle, computes stats, generates bar charts, streams insights.

(OS: Linux Mint / VS Code)

1. Setup Kaggle: `pip install kaggle`, add `~/.kaggle/kaggle.json` (chmod 600)
2. `docker compose up --build`
3. View plots in `images/`, stats in console

## CI/CD
Jenkins auto-runs on push, archives PNGs.

## Visuals
![Top Happiest](images/top_happiest.png)
![Factors](images/factor_means.png)
