from fastapi import APIRouter, HTTPException, Request
from services.shared.logger import log_operation
from services.poke_stats.database import query_pokemon

router = APIRouter()


@router.get("/stats/{name}")
async def get_stats(name: str, request: Request):
    trace_id = getattr(request.state, "trace_id", "no-trace")
    with log_operation(trace_id, "poke_stats", f"GET /stats/{name}", "get_stats"):
        result = query_pokemon(name)
        if not result:
            raise HTTPException(status_code=404, detail=f"Pokemon '{name}' not found in stats DB")
        return result
