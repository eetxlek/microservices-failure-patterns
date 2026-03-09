import pika
import json
import time
from events import OrderCreated

def callback(ch, method, properties, body):
    order = OrderCreated.model_validate_json(body)
    print(f"[PAYMENT] Procesando pago para order {order.order_id}")
    time.sleep(2)  # simula tiempo de procesamiento
    ch.basic_ack(delivery_tag=method.delivery_tag)

connection = pika.BlockingConnection(pika.ConnectionParameters("rabbitmq"))
channel = connection.channel()
channel.queue_declare(queue="orders")
channel.basic_qos(prefetch_count=1)  # evita sobrecarga
channel.basic_consume(queue="orders", on_message_callback=callback, auto_ack=False)

print("Payment consumer escuchando...")
channel.start_consuming()