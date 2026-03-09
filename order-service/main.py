from fastapi import FastAPI
import pika
import uuid
from config import RABBITMQ_HOST, RABBITMQ_PORT
from models import CreateOrderRequest, OrderCreatedEvent

# Publica el evento

app = FastAPI()

def publish(event: OrderCreatedEvent):

    connection = pika.BlockingConnection(
        pika.ConnectionParameters(RABBITMQ_HOST, RABBITMQ_PORT)
    )

    channel = connection.channel()

    channel.queue_declare(queue="orders")

    channel.basic_publish(
        exchange="",
        routing_key="orders",
        body=event.model_dump_json()
    )

@app.post("/order")

def create_order(req: CreateOrderRequest):

    order_id = str(uuid.uuid4())
    event = OrderCreatedEvent(
        order_id=order_id,
        user_id=req.user_id,
        amount=req.amount
    )

    publish(event)
    print(f"[ORDER] publishing order {event['order_id']}")

    return event