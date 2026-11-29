import pika
import json
import sys

if len(sys.argv) != 3:
    print("Usage: python driver.py NAME PATTERN")
    sys.exit(1)

name = sys.argv[1]
pattern = sys.argv[2]

connection = pika.BlockingConnection(
    pika.ConnectionParameters(host='localhost')
)

channel = connection.channel()

channel.exchange_declare(
    exchange='rapido-dispatch',
    exchange_type='topic',
    durable=True
)

result = channel.queue_declare(queue='', exclusive=True)
queue_name = result.method.queue

channel.queue_bind(
    exchange='rapido-dispatch',
    queue=queue_name,
    routing_key=pattern
)

print(f"{name} listening for: {pattern}")

def callback(ch, method, properties, body):
    try:
        message = json.loads(body)

        if 'zone' not in message:
            print(f"{name}: BAD message discarded | NACK")
            ch.basic_nack(
                delivery_tag=method.delivery_tag,
                requeue=False
            )
        else:
            print(f"{name}: Processed {method.routing_key} | ACK")
            ch.basic_ack(delivery_tag=method.delivery_tag)

    except (json.JSONDecodeError, TypeError):
        print(f"{name}: Invalid message discarded | NACK")
        ch.basic_nack(
            delivery_tag=method.delivery_tag,
            requeue=False
        )

channel.basic_consume(
    queue=queue_name,
    on_message_callback=callback
)

try:
    channel.start_consuming()
except KeyboardInterrupt:
    channel.stop_consuming()
finally:
    connection.close()
