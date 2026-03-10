import pika
from pika.adapters.blocking_connection import BlockingChannel
from pika.spec import Basic
import json
import time
import logging
from models import OrderCreatedEvent
from config import RABBITMQ_HOST, RABBITMQ_PORT, QUEUE_NAME
from pika.exceptions import AMQPConnectionError

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("payment-worker")

def process_payment(order:OrderCreatedEvent):
    """Procesa el pago (lógica real aquí)"""
    order_id = order.order_id
    amount = order.amount
    logger.info(f"💳 Procesando orden {order_id}, monto ${amount}")
    time.sleep(2)  # Simula trabajo
    logger.info(f"✅ Pago completado para orden {order_id}")
    return True

#ch es canal, method metadata como el tag id, body contenido del mensaje
def callback(ch: BlockingChannel, method: Basic.Deliver, body):
    """Se ejecuta por cada mensaje"""
    try:
        order = json.loads(body)
        print("processing payment", order)   # Simula procesamiento
        time.sleep(2)   
        #true 
        if process_payment(order):
            ch.basic_ack(delivery_tag=method.delivery_tag) # Confirma recepcion y proceso. bsic_ack es crítico, sin el los eventos no se consumen.
            print(f"[PAYMENT] processing order OK {order['order_id']}")
        #false
        else:
            ch.basic_nack(delivery_tag=method.delivery_tag, requeue=False)
            print(f"[PAYMENT] processing ERRROR order {order['order_id']}")
    except Exception as e:
        #Reencola
        logger.error(f"Error [PAYMENT] processing REENCOLA: {e} ")
        ch.basic_nack(delivery_tag=method.delivery_tag, requeue=True)

def main():
    """Loop principal con reconexión automática"""
    logger.info("🚀 Payment Worker iniciando...")
    
    while True:
        try:
            # Se conecta al host "rabbitmq"
            connection = pika.BlockingConnection(pika.ConnectionParameters(
                RABBITMQ_HOST, RABBITMQ_PORT, heartbeat=30
                )) 

            # conexion y config canal
            channel = connection.channel()                

            channel.queue_declare(queue=QUEUE_NAME, durable=True)          # declara la cola "orders"
            channel.basic_qos(prefetch_count=1)
            # config consumer
            channel.basic_consume(
                queue=QUEUE_NAME,                             # queue que escucha este servicio o método consumidor
                on_message_callback=callback,                # manejador que procesa mensajes/eventos 
                auto_ack=False
            )
            logger.info("👂 Esperando eventos en broker para procesar...")
            print("payment service listening")

            channel.start_consuming()                   # Bucle infinito escuchando mensajes
        except AMQPConnectionError:
            logger.error("❌ Conexión perdida, reconectando en 5s...")
            time.sleep(5)
        except KeyboardInterrupt:
            logger.info("👋 Cerrando worker...")
            break
        except Exception as e:
            logger.error(f"❌ Error: {e}")
            time.sleep(5)


if __name__ == "__main__":
    main()

# Flujo: servicio de orders publica en broker chanel. Este servicio consume cola y procesa con el método.
# por cada evento, extrae body, simula procesamiento, confirma recepcion. Si no hay eventos, se queda escuchando canal

#servicio sincrono. uno uno.

# cuando bsic ack responde, el evento se borra de cola de canal.