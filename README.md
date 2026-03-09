# Laboratorio de Fallos en Sistemas Distribuidos (Event-Driven Microservices)

Este repositorio contiene un sistema distribuido mínimo basado en microservicios para demostrar **escenarios comunes de fallo en arquitecturas distribuidas** y cómo pueden observarse y analizarse.

El objetivo del proyecto es documentar problemas reales de backend como:

- fallos en cascada
- particiones de red
- acumulación de mensajes en colas
- fallos en transacciones distribuidas

El sistema es **intencionadamente simple** y está diseñado para ejecutarse localmente utilizando Docker.

Este proyecto está pensado como **laboratorio práctico para estudiar el comportamiento de sistemas distribuidos bajo condiciones de fallo**.

---

# Arquitectura

El sistema combina comunicación **sincrónica (HTTP)** y **asíncrona (RabbitMQ)**.

Flujo sincrónico:

Gateway → Service A → Service B → PostgreSQL

Flujo orientado a eventos:

Producer → RabbitMQ → Consumers

Order Service → RabbitMQ → Payment Service  
Order Service → RabbitMQ → Inventory Service

---

# Componentes del Sistema

## Gateway
Punto de entrada del sistema. Recibe peticiones HTTP y las redirige a servicios internos.

## Service A
Servicio intermedio que llama a Service B. Se utiliza para demostrar fallos en cascada y problemas de latencia.

## Service B
Servicio de datos conectado a PostgreSQL.

## PostgreSQL
Base de datos utilizada por Service B.

## RabbitMQ
Broker de mensajería utilizado para comunicación asíncrona.

## Order Service
Servicio que crea pedidos y publica eventos en RabbitMQ.

## Payment Service
Consumidor de eventos que simula el procesamiento de pagos.

## Inventory Service
Consumidor de eventos que simula la reserva de inventario.

## Producer
Generador de eventos utilizado para crear carga en RabbitMQ durante los experimentos.

## Consumer
Workers simples que procesan mensajes de la cola para demostrar acumulación de eventos y backpressure.

---

# Stack Tecnológico

- Python
- FastAPI
- PostgreSQL
- RabbitMQ
- Docker
- SQLAlchemy
- Pydantic

---

# Estructura del Repositorio

```
distributed-systems-lab

docker-compose.yml

gateway/
service-A/
service-B/
order-service/
payment-service/
inventory-service/

producer/
consumer/
infra/
```

---

# Cómo ejecutar el sistema

Levantar todos los servicios con Docker:

```
docker-compose up --build
```

Servicios disponibles:

* Gateway → http://localhost:8000
* Panel de RabbitMQ → http://localhost:15672
* PostgreSQL → puerto 5432

Credenciales por defecto de RabbitMQ:
user: guest
password: guest

---

# Experimentos

Este repositorio está diseñado para reproducir distintos tipos de fallos en sistemas distribuidos.

## 1. Fallo en Cascada (Cascading Failure)

Arquitectura:

Gateway → Service A → Service B → Database

Service B introduce latencia artificial.

Ejemplo:

```
sleep(5)
```

Cuando muchas peticiones llegan al sistema, Service A queda bloqueado esperando la respuesta de Service B, lo que puede provocar:

- aumento de latencia
- agotamiento de threads
- propagación del fallo a servicios upstream

Conceptos demostrados:

* fallos en cascada
* timeouts
* tormentas de reintentos (retry storms)
* circuit breakers

---

## 2. Partición de Red

Simulación de fallo de red entre servicios.

Ejemplo:

```
docker network disconnect <network> service-B
```

Service A experimentará timeouts al intentar llamar a Service B.

Conceptos demostrados:

* fallos parciales
* teorema CAP
* tormentas de reintentos

---

## 3. Acumulación de Mensajes en Cola (Queue Backlog)

El servicio de pedidos produce eventos más rápido de lo que los consumidores pueden procesarlos.

Arquitectura:

Producer → RabbitMQ → Consumers

Los consumidores procesan mensajes lentamente:

```
sleep(2)
```

Esto genera acumulación de mensajes en la cola y retraso en el procesamiento.

Conceptos demostrados:

* backpressure
* acumulación en colas
* entrega al menos una vez (at-least-once delivery)
* consumidores idempotentes

---

## 4. Fallo en Transacción Distribuida

La creación de un pedido desencadena un flujo de procesamiento:

Order → Payment → Inventory

Si el servicio de inventario falla después de procesar el pago, el sistema queda en un estado inconsistente.

Conceptos demostrados:

* transacciones distribuidas
* patrón Saga
* acciones compensatorias
* consistencia eventual

---

# Generar carga en RabbitMQ

Para generar eventos de prueba:

```
docker compose run producer
```

Esto producirá múltiples eventos que serán procesados por los consumidores.

---

# Objetivos del Proyecto

Este repositorio demuestra conocimientos prácticos sobre:

* fallos en sistemas distribuidos
* arquitecturas de microservicios
* mensajería asíncrona
* patrones de tolerancia a fallos
* consistencia eventual

El código es deliberadamente sencillo para que el foco esté en **observar el comportamiento del sistema bajo condiciones de fallo**.

---

# Posibles Mejoras Futuras

Extensiones posibles:

* Implementación de circuit breaker
* Reintentos con backoff exponencial
* Implementación del patrón Outbox
* Observabilidad (Prometheus + Grafana)
* Scripts de chaos testing
* Pruebas de carga con k6

---

# Nota

Este proyecto **no pretende ser un sistema listo para producción**.  
El objetivo es demostrar comportamientos típicos de sistemas distribuidos y servir como entorno de experimentación.

## Stack
- Python 3.11
- FastAPI
- PostgreSQL
- RabbitMQ
- Docker
- Docker Compose
- Pydantic
- SQLAlchemy

# Author
Estibaliz Etxaburu
08/03/2026