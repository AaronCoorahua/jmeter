from fastapi import FastAPI
from services.shared.logger import TracingMiddleware
from services.poke_api.routes import router

app = FastAPI(title="POKE API")
app.add_middleware(TracingMiddleware, module_name="poke_api")
app.include_router(router)
