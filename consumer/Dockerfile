FROM python:3.12-slim-bookworm

WORKDIR /app

# Instala dependencias
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# Ejecuta el consumer que escuchará RabbitMQ  |  # o inventory_consumer.py
CMD ["python", "payment_consumer.py"] 