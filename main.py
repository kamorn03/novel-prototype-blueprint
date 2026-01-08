from __future__ import annotations

from fastapi import FastAPI

from prompten.presets import built_in_presets
from database import get_database
from config import config
from routes.presets import router as presets_router
from routes.corpus import router as corpus_router
from routes.projects import router as projects_router
from routes.agent import router as agent_router


app = FastAPI(title=config.APP_NAME, version=config.VERSION, debug=config.DEBUG)


@app.on_event("startup")
def _load_presets() -> None:
    """Load built-in presets into database on startup"""
    db = get_database()
    for preset_id, preset_data in built_in_presets().items():
        try:
            db.save_preset(preset_id, preset_data)
        except Exception as e:
            # Log error but don't crash if database is not available
            print(f"Warning: Could not save preset {preset_id}: {e}")


app.include_router(presets_router)
app.include_router(corpus_router)
app.include_router(projects_router)
app.include_router(agent_router)
