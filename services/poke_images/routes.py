import os
from fastapi import APIRouter, HTTPException, Request
from services.shared.logger import log_operation

router = APIRouter()

IMAGES_DIR = os.path.join(os.path.dirname(__file__), "..", "..", "data", "pokemon_images")

_name_to_folder: dict[str, str] = {}


def _build_index():
    if _name_to_folder:
        return
    if not os.path.isdir(IMAGES_DIR):
        return
    for folder in os.listdir(IMAGES_DIR):
        folder_path = os.path.join(IMAGES_DIR, folder)
        if os.path.isdir(folder_path):
            _name_to_folder[folder.lower().strip()] = folder


def _find_image(name: str) -> str | None:
    _build_index()
    folder_name = _name_to_folder.get(name.lower().strip())
    if not folder_name:
        return None

    folder_path = os.path.join(IMAGES_DIR, folder_name)
    for filename in sorted(os.listdir(folder_path)):
        if filename.lower().endswith((".jpg", ".jpeg", ".png")):
            return f"{folder_name}/{filename}"

    return None


@router.get("/image/{name}")
async def get_image(name: str, request: Request):
    trace_id = getattr(request.state, "trace_id", "no-trace")
    with log_operation(trace_id, "poke_images", f"GET /image/{name}", "get_image"):
        relative_path = _find_image(name)
        if not relative_path:
            raise HTTPException(status_code=404, detail=f"Image not found for '{name}'")
        return {"image_url": f"http://localhost:8003/static/{relative_path}"}
