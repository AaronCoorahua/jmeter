from fastapi import APIRouter, Request
from services.shared.models import PokemonSearchRequest
from services.search_api.orchestrator import orchestrate

router = APIRouter()


@router.post("/poke/search")
async def search_pokemon(body: PokemonSearchRequest, request: Request):
    trace_id = getattr(request.state, "trace_id", "no-trace")
    result = await orchestrate(body.Pokemon_Name, trace_id)
    return result
