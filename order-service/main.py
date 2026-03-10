from contextlib import asynccontextmanager
import time
import threading
import logging
from fastapi import FastAPI, HTTPException
import pika
import uuid
from models import OrderCreatedEvent
from config import RABBITMQ_HOST, RABBITMQ_PORT, QUEUE_NAME
from models import CreateOrderRequest, OrderCreatedEvent
from pika.exceptions import AMQPConnectionError, StreamLostError

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("order-service")

class RabbitMQClient:
    """Cliente singleton para RabbitMQ"""
    _instance = None
    _lock = threading.Lock()

    def __new__(cls):
        with cls._lock:
            if cls._instance is None:
                cls._instance = super().__new__(cls)
                cls._instance.connection = None
                cls._instance.channel = None
                cls._instance.connected = False
            return cls._instance

    def connect(self, max_attempts=10, retry_delay=3):
        """Conecta a RabbitMQ con reintentos"""
        for attempt in range(max_attempts):
            try:
                logger.info(f"Conectando a RabbitMQ (intento {attempt+1}/{max_attempts})...")
                self.connection = pika.BlockingConnection(
                    pika.ConnectionParameters(
                        host=RABBITMQ_HOST,
                        port=RABBITMQ_PORT,
                        heartbeat=30,  # Para detectar conexiones muertas
                        blocked_connection_timeout=30
                    )
                )
                self.channel = self.connection.channel()
                self.channel.queue_declare(queue=QUEUE_NAME, durable=True)
                self.connected = True
                logger.info("✅ Conectado a RabbitMQ")
                return True
                
            except AMQPConnectionError as e:
                logger.error(f"❌ Intento {attempt+1} fallido: {e}")
                if attempt < max_attempts - 1:
                    logger.info(f"Esperando {retry_delay}s...")
                    time.sleep(retry_delay)
                else:
                    logger.error("No se pudo conectar a RabbitMQ")
                    self.connected = False
                    return False
                # habia problema de tipado. event el ide cree  que es dict... si pones tipo ya lo tratacomo objeto.
    def publish(self, event: OrderCreatedEvent):
        """Publica un mensaje con verificación de conexión"""
        if not self.connected or not self.connection or self.connection.is_closed:
            logger.warning("Conexión perdida, reconectando...")
            if not self.connect(max_attempts=3):
                raise Exception("No hay conexión a RabbitMQ disponible")
        
        try:
            self.channel.basic_publish(
                exchange="",
                routing_key=QUEUE_NAME,
                body=event.model_dump_json().encode('utf-8'),
                properties=pika.BasicProperties(
                    delivery_mode=2,  # Mensaje persistente
                    content_type="application/json"
                )
            )
            logger.info(f"📤 Evento publicado: {event.order_id}")
            return True
            
        except (AMQPConnectionError, StreamLostError) as e:
            logger.error(f"Error publicando: {e}")
            self.connected = False
            raise

    def close(self):
        """Cierra la conexión graceful"""
        if self.channel and self.channel.is_open:
            self.channel.close()
        if self.connection and self.connection.is_open:
            self.connection.close()
        logger.info("👋 Conexión RabbitMQ cerrada")

# Instancia global del cliente
rabbit_client = RabbitMQClient()

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Maneja el ciclo de vida de la app"""
    logger.info("🚀 Iniciando Order Service...")
    # Conectar al inicio
    rabbit_client.connect()
    yield
    # Cerrar al terminar
    rabbit_client.close()
    logger.info("👋 Order Service detenido")

app = FastAPI(lifespan=lifespan)

@app.post("/order")
def create_order(req: CreateOrderRequest):
    """
     Crea una orden y publica el evento
     """
    order_id = str(uuid.uuid4())
    event = OrderCreatedEvent(
        order_id=order_id,
        user_id=req.user_id,
        amount=req.amount
    )
    try:
        #publish(event)
        rabbit_client.publish(event)
    except Exception as e:
        logger.error(f"❌ Error crítico publicando orden {order_id}: {e}")
        # Aquí podrías guardar en BD local para reintentar después
        raise HTTPException(status_code=503, detail="Servicio no disponible temporalmente")
    
     # event NO es un dict {event['order_id']}, es un objeto {event.order_id}
    print(f"[ORDER] publishing order {order_id}") 

    return event