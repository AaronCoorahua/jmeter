import asyncio
import httpx
from services.shared.logger import log_operation

POKE_API_URL = "http://localhost:8001"
POKE_STATS_URL = "http://localhost:8002"
POKE_IMAGES_URL = "http://localhost:8003"


async def orchestrate(pokemon_name: str, trace_id: str) -> dict:
    headers = {"X-Trace-ID": trace_id}
    name = pokemon_name.lower().strip()

    async with httpx.AsyncClient(timeout=10.0) as client:
        with log_operation(trace_id, "search_api", f"ORCHESTRATE /{name}", "orchestrate"):
            results = await asyncio.gather(
                client.get(f"{POKE_API_URL}/pokemon/{name}", headers=headers),
                client.get(f"{POKE_STATS_URL}/stats/{name}", headers=headers),
                client.get(f"{POKE_IMAGES_URL}/image/{name}", headers=headers),
                return_exceptions=True,
            )

    poke_resp, stats_resp, image_resp = results

    response = {"name": name, "stats": None, "image": None}

    if not isinstance(poke_resp, Exception) and poke_resp.status_code == 200:
        response["name"] = poke_resp.json().get("name", name)

    if not isinstance(stats_resp, Exception) and stats_resp.status_code == 200:
        response["stats"] = stats_resp.json().get("stats")

    if not isinstance(image_resp, Exception) and image_resp.status_code == 200:
        response["image"] = image_resp.json().get("image_url")

    # search_api siempre responde 200 — los campos null indican qué servicio falló
    return response
