import httpx

POKEAPI_BASE = "https://pokeapi.co/api/v2/pokemon"

_cache: dict[str, dict] = {}


def is_cached(name: str) -> bool:
    return name.lower().strip() in _cache


async def fetch_pokemon(name: str) -> dict:
    key = name.lower().strip()

    if key in _cache:
        return _cache[key]

    async with httpx.AsyncClient(timeout=15.0) as client:
        response = await client.get(f"{POKEAPI_BASE}/{key}/")
        response.raise_for_status()
        data = response.json()

    result = {
        "id": data["id"],
        "name": data["name"],
        "height": data["height"],
        "weight": data["weight"],
        "types": [t["type"]["name"] for t in data["types"]],
        "base_experience": data.get("base_experience"),
    }

    _cache[key] = result
    return result
