import asyncio
from fastapi import APIRouter, HTTPException, Request
from services.shared.logger import log_operation
from services.poke_api.client import fetch_pokemon, is_cached

THROTTLE_SECONDS = 1

router = APIRouter()


@router.get("/pokemon/{name}")
async def get_pokemon(name: str, request: Request):
    trace_id = getattr(request.state, "trace_id", "no-trace")

    # Throttle antes de medir latencia: solo en cache miss para no saturar pokeapi.co
    if not is_cached(name):
        await asyncio.sleep(THROTTLE_SECONDS)

    # log_operation solo mide el tiempo real de la llamada (cache hit o fetch)
    with log_operation(trace_id, "poke_api", f"GET /pokemon/{name}", "get_pokemon"):
        try:
            return await fetch_pokemon(name)
        except Exception as e:
            raise HTTPException(status_code=502, detail=f"PokeAPI error: {str(e)}")
