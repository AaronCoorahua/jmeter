import os
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from services.shared.logger import TracingMiddleware
from services.poke_images.routes import router

app = FastAPI(title="POKE Images")
app.add_middleware(TracingMiddleware, module_name="poke_images")
app.include_router(router)

IMAGES_DIR = os.path.join(os.path.dirname(__file__), "..", "..", "data", "pokemon_images")
os.makedirs(IMAGES_DIR, exist_ok=True)
app.mount("/static", StaticFiles(directory=IMAGES_DIR), name="static")
