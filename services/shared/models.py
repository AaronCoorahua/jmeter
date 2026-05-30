from pydantic import BaseModel
from typing import Optional


class PokemonSearchRequest(BaseModel):
    Pokemon_Name: str


class PokemonStats(BaseModel):
    hp: int
    attack: int
    defense: int
    sp_atk: int
    sp_def: int
    speed: int
    total: int


class PokemonSearchResponse(BaseModel):
    name: str
    stats: Optional[dict] = None
    image: Optional[str] = None
