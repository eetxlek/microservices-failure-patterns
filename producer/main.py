import pika
import json
import uuid
from events import OrderCreated

connection = pika.BlockingConnection(pika.ConnectionParameters("rabbitmq"))
channel = connection.channel()
channel.queue_declare(queue="orders")

for i in range(10):
    order = OrderCreated(order_id=str(uuid.uuid4()), user_id=f"user{i}", amount=100+i)
    channel.basic_publish(
        exchange="",
        routing_key="orders",
        body=order.model_dump_json()
    )
    print(f"Publicado order {order.order_id}")

connection.close()