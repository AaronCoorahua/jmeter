from contextlib import asynccontextmanager
from fastapi import FastAPI
from services.shared.logger import TracingMiddleware
from services.poke_stats.routes import router
from services.poke_stats.database import init_db


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(title="POKE Stats", lifespan=lifespan)
app.add_middleware(TracingMiddleware, module_name="poke_stats")
app.include_router(router)
