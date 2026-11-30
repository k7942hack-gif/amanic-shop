from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from database import get_products

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"]
)

@app.get("/products")
async def products():
    items = await get_products()

    return [
        {
            "id": p[0],
            "name": p[1],
            "price": p[2],
            "description": p[3],
            "category": p[4],
            "photo_id": p[5]
        }
        for p in items
    ]