# World Happiness Dashboard – Docker + Jenkins + Kafka

Downloads **World Happiness Report** from Kaggle, computes stats, generates charts, streams insights.

(OS: Linux Mint / VS Code)

Example output:
Top 5 Happiest Countries:
  Norway: 7.537
  Denmark: 7.522
  Iceland: 7.504
  Switzerland: 7.494
  Finland: 7.469

## CI/CD
Jenkins auto-runs on push, archives PNGs.

Technologies Used
Python 3.11 - Data analysis
Pandas - Data manipulation
Matplotlib/seaborn - Visualization
Docker - containerization
Docker Compose - multi-container orchestration
Kafka - Message streaming  (decouples the producer and consumers - enable multiple services)
Jenkins - CI/CD automation
Kaggle API - Data source


<Prerequisites>
1. Docker Desktop 
    windows/Mac: Install Docker Desktop
    Linux: Install Docker Engine + Docker Compose plugin
2. Kaggle API Key (free to join Kaggle - go to setting - click 'Generate key')

<How to run pipeline>
docker compose up -d --build   # -d means detached mode
docker compose logs -f happiness-app    # -f means -follow (real-time) / exit by CNTL + C

<After Running>
docker compose down -v      # -v remove all data.  'stop' does not remove the containers.  


<Architecture Overview>
Jenkins -> Zookeeper (Kafka coordinator) -> Kafka -> download and analyze 
    --> happiness-consumer (listen to Kafka & print statistics)
