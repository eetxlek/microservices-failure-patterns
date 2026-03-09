FROM python:3.12-slim-bookworm

WORKDIR /app

# Instala dependencias
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# Comando para ejecutar el producer
CMD ["python", "main.py"]