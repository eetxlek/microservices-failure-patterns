import pika
from pika.adapters.blocking_connection import BlockingChannel
from pika.spec import Basic, BasicProperties
import json
import random

# servicio que falla el 50% de las veces que trata de consumir
#simula fallo SAGA  -> distributed transaction failure

def callback(ch: BlockingChannel, method: Basic.Deliver, properties:BasicProperties, body):

    order = json.loads(body)
    
    if random.random() < 0.5:        # random entre 0 y 1. if, simula que no hay stock interrumpe el procesamiento.
        print(f"[INVENTORY] failure {order['order_id']}")
        raise Exception("inventory error")  # rompe flujo y no envia la confirmacion a broker. Así no se borra el evento, se reencola.
        # La conexion cierra si no se maneja ese rise expection

    #cuando if ok, confirma al broker con el basik_ack    
    print(f"[INVENTORY] reserved {order['order_id']}")

    ch.basic_ack(delivery_tag=method.delivery_tag)

connection = pika.BlockingConnection(pika.ConnectionParameters("rabbitmq"))

channel = connection.channel()

channel.queue_declare(queue="orders")

channel.basic_consume(
    queue="orders",
    on_message_callback=callback
)

channel.start_consuming()

#servicio inventory que tambien consume la cola de orders del canal de rabbit

#  si quisiera un caso mas realista usando BD:

# def callback(ch, method, properties, body):
#    order = json.loads(body)

#    item = session.query(Item).filter_by(id=order['item_id']).first()      # coge item por id del body, si no estoy o id, fallo y reencola en broker
#    if not item or item.stock <= 0:
#        print(f"[INVENTORY] failure {order['order_id']} - no stock")
        # no hacemos basic_ack -> se reencola
#        return

#    item.stock -= 1
#    session.commit()
#    print(f"[INVENTORY] reserved {order['order_id']} stock left {item.stock}")

#    ch.basic_ack(delivery_tag=method.delivery_tag)

#ESTO GENERARIA UNA INCONSISTENCIA PORQUE EVENTO SE REENCOLA PERO STOCK BAJA Y BASE DE DATOS COMITEA. ERROR GORDO ESTO EN PRODUCCION.
#AQUI SERIA PERFECTO PATRON OUTBOX,
# ADEMAS EL CONSUMIDOR DEBE SER IDEMPOTENTE -> VERIFICAR SI EVENTO PROCESADO O NO POR EL OTRO ANTES DE DESCONTAR STOCK.