import pika
from pika.adapters.blocking_connection import BlockingChannel
from pika.spec import Basic
import json
import random
import logging
import time
from models import OrderCreatedEvent
from config import RABBITMQ_HOST, RABBITMQ_PORT, QUEUE_NAME
from pika.exceptions import AMQPConnectionError

# servicio que falla el 2% de las veces que trata de consumir
# patron SAGA  -> distributed transaction failure -> si falla, garantiza consistencia eventual.

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("inventory-worker")

def update_inventory(order:OrderCreatedEvent):
    """Actualiza el inventario (lógica real aquí)"""
    order_id = order.order_id
    amount = order.amount
    item_id = order.item_id
    
    logger.info(f"📦 Actualizando inventario para orden {order_id}")
    # SIMULACIÓN: Lógica de inventario
    # - Verificar disponibilidad
    # - Reservar productos
    # - Actualizar stock
    
    time.sleep(1.5)  # Simula trabajo con posible fallo
    if random.random() < 0.98:
        logger.info(f"✅ Inventario actualizado para orden {order_id}")
        return True
    else:
        logger.warning(f"⚠️ Sin stock para orden {order_id}")
        return False

def callback(ch: BlockingChannel, method: Basic.Deliver, body):
    """Se ejecuta por cada mensaje"""
    try:
        order = json.loads(body)
        logger.info(f"📥 Recibida orden: {order}")
        
        if update_inventory(order):
            ch.basic_ack(delivery_tag=method.delivery_tag)
            logger.info(f"✅ Inventory OK: {order['order_id']}")
        else:
            ch.basic_nack(delivery_tag=method.delivery_tag, requeue=False)
            logger.info(f"❌ Inventory ERROR (no stock): {order['order_id']}")
            
    except json.JSONDecodeError as e:
        logger.error(f"❌ Error decodificando JSON: {e}")
        ch.basic_nack(delivery_tag=method.delivery_tag, requeue=False)
    except Exception as e:
        logger.error(f"❌ Error inesperado, reencolando: {e}")
        ch.basic_nack(delivery_tag=method.delivery_tag, requeue=True)

def main():
    """Loop principal con reconexión automática"""
    logger.info("🚀 Inventory Worker iniciando...")
    
    while True:
        try:
            # Conectar a RabbitMQ
            connection = pika.BlockingConnection(
                pika.ConnectionParameters(
                    host=RABBITMQ_HOST,
                    port=RABBITMQ_PORT,
                    heartbeat=30
                )
            )
            channel = connection.channel()
            
            # Configurar cola y consumidor
            channel.queue_declare(queue=QUEUE_NAME, durable=True)
            channel.basic_qos(prefetch_count=1)
            channel.basic_consume(
                queue=QUEUE_NAME,
                on_message_callback=callback,
                auto_ack=False
            )
            
            logger.info("👂 Esperando eventos para procesar inventario...")
            print("inventory service listening")
            channel.start_consuming()
            
        except AMQPConnectionError:
            logger.error("❌ Conexión perdida, reconectando en 5s...")
            time.sleep(5)
        except KeyboardInterrupt:
            logger.info("👋 Cerrando inventory worker...")
            break
        except Exception as e:
            logger.error(f"❌ Error: {e}")
            time.sleep(5)

if __name__ == "__main__":
    main()

#servicio inventory que tambien consume la cola de orders del canal de rabbit

#  si quisiera un caso mas realista usando BD:

# def callback(ch, method, properties, body):
#    order = json.loads(body)

#    item = session.query(Item).filter_by(id=order['item_id']).first()      # coge item por id del body, si no existe, falla y reencola en broker
#    if not item or item.stock <= 0:
#        print(f"[INVENTORY] failure {order['order_id']} - no stock")
         # no hace basic_ack -> se reencola
#        return

#    item.stock -= 1
#    session.commit()
#    print(f"[INVENTORY] reserved {order['order_id']} stock left {item.stock}")

#    ch.basic_ack(delivery_tag=method.delivery_tag)

# ESTO GENERARIA UNA INCONSISTENCIA PORQUE EVENTO SE REENCOLA PERO STOCK BAJA Y BASE DE DATOS COMITEA. ERROR EN PRODUCCION.
# AQUI SERIA PERFECTO PATRON OUTBOX,
# ADEMAS EL CONSUMIDOR DEBE SER IDEMPOTENTE -> VERIFICA SI EVENTO PROCESADO O NO POR OTRO SERVICIO ANTES DE DESCONTAR STOCK.