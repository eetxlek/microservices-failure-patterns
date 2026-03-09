import pika
import json
import random
from events import OrderCreated

def callback(ch, method, properties, body):
    order = OrderCreated.model_validate_json(body)
    if random.random() < 0.5:
        print(f"[INVENTORY] Fallo reservando inventario para order {order.order_id}")
        # raise Exception("Inventory failure")  # opcional para SAGA demo
    else:
        print(f"[INVENTORY] Inventario reservado para order {order.order_id}")
    ch.basic_ack(delivery_tag=method.delivery_tag)

connection = pika.BlockingConnection(pika.ConnectionParameters("rabbitmq"))
channel = connection.channel()
channel.queue_declare(queue="orders")
channel.basic_qos(prefetch_count=1)
channel.basic_consume(queue="orders", on_message_callback=callback, auto_ack=False)

print("Inventory consumer escuchando...")
channel.start_consuming()