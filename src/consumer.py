from confluent_kafka import Consumer
import json

def consume_stats():
    consumer = Consumer({'bootstrap.servers': 'kafka:9092', 'group.id': 'happiness-consumer', 'auto.offset.reset': 'earliest'})
    consumer.subscribe(['happiness-stats'])
    
    print("Listening for happiness statistics from kafka...")
    print("="*60)

    try: 
        while True:
            msg = consumer.poll(1.0)

            if msg is None:
                continue
            if msg.error():
                print(f"Error: {msg.error()}")
                continue

            stats = json.loads(msg.value().decode('utf-8'))

            print(f"\n Received Statistics at {stats['timestamp']}")
        
    except KeyboardInterrupt:
        print("\n\nStoping consumer...")
    finally:
        consumer.close()

if __name__ == "__main__":
    consume_stats()
