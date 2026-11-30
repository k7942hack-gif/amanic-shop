
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from io import BytesIO

from database import get_products
from main import bot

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

@app.get("/photo/{photo_id}")
async def get_photo(photo_id: str):
    file = await bot.get_file(photo_id)

    photo = BytesIO()
    await bot.download_file(
        file.file_path,
        destination=photo
    )

    photo.seek(0)

    return StreamingResponse(
        photo,
        media_type="image/jpeg"
    )
