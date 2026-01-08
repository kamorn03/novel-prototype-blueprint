from fastapi import APIRouter

from prompten.models import CreatePresetRequest, Preset
from database import get_database

router = APIRouter()


@router.get("/presets")
def list_presets():
    """List all available presets"""
    db = get_database()
    presets = db.get_all_presets()
    return {
        "count": len(presets),
        "presets": [
            {"preset_id": k, **v}
            for k, v in presets.items()
        ],
    }


@router.post("/presets/custom")
def create_preset(req: CreatePresetRequest):
    """Create a custom preset"""
    db = get_database()
    p: Preset = req.preset
    db.save_preset(p.preset_id, p.model_dump())
    return {"status": "ok", "preset_id": p.preset_id}