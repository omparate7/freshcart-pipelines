import pika
import json
import random
import time
import uuid
from datetime import datetime

connection = pika.BlockingConnection(
    pika.ConnectionParameters(host='localhost')
)
channel = connection.channel()

channel.exchange_declare(
    exchange='rapido-dispatch',
    exchange_type='topic',
    durable=True
)

cities = {
    'bangalore': ['koramangala', 'indiranagar', 'whitefield'],
    'chennai': ['tnagar', 'velachery', 'adyar']
}

types = ['ride', 'food']
count = 0

print("Dispatcher started...")

try:
    while True:
        count += 1

        city = random.choice(list(cities.keys()))
        zone = random.choice(cities[city])
        order_type = random.choice(types)

        message = {
            'id': str(uuid.uuid4()),
            'city': city,
            'zone': zone,
            'type': order_type,
            'ts': datetime.now().isoformat()
        }

        # Every 10th message is malformed: remove zone
        if count % 10 == 0:
            del message['zone']
            print(f"Sending BAD message #{count}")

        routing_key = f"{city}.{zone}.{order_type}"

        channel.basic_publish(
            exchange='rapido-dispatch',
            routing_key=routing_key,
            body=json.dumps(message)
        )

        if count % 10 != 0:
            print(f"Published GOOD message #{count}: {routing_key}")

        time.sleep(2)

except KeyboardInterrupt:
    print("Dispatcher stopped.")

finally:
    connection.close()
