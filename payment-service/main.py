import pika
from pika.adapters.blocking_connection import BlockingChannel
from pika.spec import Basic, BasicProperties
import json
import time
from config import RABBITMQ_HOST, RABBITMQ_PORT

#consumidor de orders de Rabbit que procesa pagos
#funcion manejadora

#ch es canal, method metadata como el tag id, body contenido del mensaje
def callback(ch: BlockingChannel, method: Basic.Deliver, properties:BasicProperties, body):

    order = json.loads(body)

    print("processing payment", order)   # Simula procesamiento

    time.sleep(2)                       # Simula tiempo de procesamiento

    ch.basic_ack(delivery_tag=method.delivery_tag)   # Confirma recepcion y proceso. bsic_ack es crítico, sin el los eventos no se consumen.
    print(f"[PAYMENT] processing order {order['order_id']}")

 # Se conecta al host "rabbitmq"
connection = pika.BlockingConnection(pika.ConnectionParameters(
       RABBITMQ_HOST, RABBITMQ_PORT
    )) 

# conexion y config canal
channel = connection.channel()                

channel.queue_declare(queue="orders")          # declara la cola "orders"

# config consumer
channel.basic_consume(
    queue="orders",                             # queue que escucha este servicio o método consumidor
    on_message_callback=callback                # manejador que procesa mensajes/eventos 
)

print("payment service listening")

channel.start_consuming()                   # Bucle infinito escuchando mensajes

# Flujo: servicio de orders publica en broker chanel. Este servicio consume cola y procesa con el método.
# por cada evento, extrae body, simula procesamiento, confirma recepcion. Si no hay eventos, se queda escuchando canal

#servicio sincrono. uno uno.

# cuando bsic ack responde, el evento se borra de cola de canal.