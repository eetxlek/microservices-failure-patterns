from fastapi import FastAPI
import httpx

# Llama a servicio B que devuelve data de service A
# puedes simular:
# timeout
# retry
# circuit breaker

app = FastAPI()

SERVICE_B = "http://service-b:8000"

@app.get("/process/{id}")
async def process(id: str):

    async with httpx.AsyncClient(timeout=10) as client:
        r = await client.get(f"{SERVICE_B}/data/{id}")
    print(f"[service-A] order {id}")
    return {
        "service": "A",
        "data": r.json()
    }