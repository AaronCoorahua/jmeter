from fastapi import FastAPI
from services.shared.logger import TracingMiddleware
from services.search_api.routes import router

app = FastAPI(title="Search API - Gateway")
app.add_middleware(TracingMiddleware, module_name="search_api")
app.include_router(router)
