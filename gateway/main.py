from fastapi import FastAPI
import httpx

# Gateway solo proxy a service A

app = FastAPI()

SERVICE_A = "http://service-a:8000"

@app.get("/process/{id}")
async def process(id: str):

    async with httpx.AsyncClient() as client:
        r = await client.get(f"{SERVICE_A}/process/{id}")

    return r.json()