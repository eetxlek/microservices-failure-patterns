from fastapi import FastAPI
from db import get_data
import time

#Produce fallo cascada experiment

app = FastAPI()

@app.get("/data/{id}")
def data(id: str):

    time.sleep(5)  # fallo artificial

    result = get_data(id)

    print(f"[service-B] order {id}")

    return {
        "service": "B",
        "result": result
    }