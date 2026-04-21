"""WebUI roleplay character card management API routes."""

import json
import time
from pathlib import Path
from typing import Any

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

from app.platform.auth.middleware import verify_webui_key
from app.platform.paths import data_path

router = APIRouter(
    prefix="/webui/api/roleplay",
    dependencies=[Depends(verify_webui_key)],
    tags=["WebUI - Roleplay"],
)

# Character card storage path
CHARACTERS_DIR = data_path("characters")
CHARACTERS_DIR.mkdir(parents=True, exist_ok=True)


class CharacterCard(BaseModel):
    """Character card model compatible with SillyTavern format."""

    id: str = Field(..., description="Unique character ID")
    name: str = Field(..., description="Character name")
    description: str = Field(default="", description="Character description")
    personality: str = Field(default="", description="Character personality traits")
    scenario: str = Field(default="", description="Current scenario/world setting")
    first_mes: str = Field(default="", description="First message from character")
    mes_example: str = Field(default="", description="Example dialogue")
    system_prompt: str = Field(default="", description="System-level roleplay prompt")
    world_info: list[dict[str, Any]] = Field(
        default_factory=list, 
        description="World info entries (Lorebook). Each entry can have 'key', 'content', 'enabled', and optional 'keywords' for trigger-based injection"
    )
    enabled: bool = Field(default=True, description="Whether this character is active")
    created_at: int = Field(default_factory=lambda: int(time.time()))
    updated_at: int = Field(default_factory=lambda: int(time.time()))


class RoleplayConfig(BaseModel):
    """Roleplay injection configuration."""

    enabled: bool = Field(default=False, description="Enable roleplay injection")
    active_character_id: str = Field(default="", description="Currently active character")
    injection_position: str = Field(
        default="start", description="Where to inject: start, before_user, after_system"
    )
    priority_level: str = Field(default="high", description="Priority: high, medium")
    include_world_info: bool = Field(default=True, description="Include world info entries")
    include_example_dialogue: bool = Field(
        default=True, description="Include example dialogue (recommended for anti-refusal)"
    )
    deep_immersion_mode: bool = Field(
        default=False, description="Enable stronger anti-refusal prompts for maximum freedom"
    )
    post_history_reinforcement: bool = Field(
        default=True, description="Add reinforcement prompt after chat history"
    )


def _get_character_path(character_id: str) -> Path:
    """Get the file path for a character card."""
    return CHARACTERS_DIR / f"{character_id}.json"


def _load_character(character_id: str) -> CharacterCard | None:
    """Load a character card from disk."""
    path = _get_character_path(character_id)
    if not path.exists():
        return None
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        return CharacterCard(**data)
    except Exception:
        return None


def _save_character(character: CharacterCard) -> None:
    """Save a character card to disk."""
    path = _get_character_path(character.id)
    character.updated_at = int(time.time())
    with open(path, "w", encoding="utf-8") as f:
        json.dump(character.model_dump(), f, ensure_ascii=False, indent=2)


def _load_config() -> RoleplayConfig:
    """Load roleplay configuration."""
    config_path = data_path("roleplay_config.json")
    if not config_path.exists():
        return RoleplayConfig()
    try:
        with open(config_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        return RoleplayConfig(**data)
    except Exception:
        return RoleplayConfig()


def _save_config(config: RoleplayConfig) -> None:
    """Save roleplay configuration."""
    config_path = data_path("roleplay_config.json")
    with open(config_path, "w", encoding="utf-8") as f:
        json.dump(config.model_dump(), f, ensure_ascii=False, indent=2)


@router.get("/characters")
async def list_characters():
    """List all character cards."""
    characters = []
    for path in CHARACTERS_DIR.glob("*.json"):
        try:
            with open(path, "r", encoding="utf-8") as f:
                data = json.load(f)
            characters.append(CharacterCard(**data))
        except Exception:
            continue
    
    characters.sort(key=lambda c: c.updated_at, reverse=True)
    return JSONResponse({"characters": [c.model_dump() for c in characters]})


@router.get("/characters/{character_id}")
async def get_character(character_id: str):
    """Get a specific character card."""
    character = _load_character(character_id)
    if not character:
        raise HTTPException(404, "Character not found")
    return JSONResponse(character.model_dump())


@router.post("/characters")
async def create_character(character: CharacterCard):
    """Create a new character card."""
    if _get_character_path(character.id).exists():
        raise HTTPException(400, "Character ID already exists")
    
    _save_character(character)
    return JSONResponse({"status": "ok", "character": character.model_dump()})


@router.put("/characters/{character_id}")
async def update_character(character_id: str, character: CharacterCard):
    """Update an existing character card."""
    if character_id != character.id:
        raise HTTPException(400, "Character ID mismatch")
    
    if not _get_character_path(character_id).exists():
        raise HTTPException(404, "Character not found")
    
    _save_character(character)
    return JSONResponse({"status": "ok", "character": character.model_dump()})


@router.delete("/characters/{character_id}")
async def delete_character(character_id: str):
    """Delete a character card."""
    path = _get_character_path(character_id)
    if not path.exists():
        raise HTTPException(404, "Character not found")
    
    path.unlink()
    return JSONResponse({"status": "ok"})


@router.get("/config")
async def get_config():
    """Get roleplay configuration."""
    config = _load_config()
    return JSONResponse(config.model_dump())


@router.put("/config")
async def update_config(config: RoleplayConfig):
    """Update roleplay configuration."""
    _save_config(config)
    return JSONResponse({"status": "ok", "config": config.model_dump()})


@router.post("/build-prompt")
async def build_roleplay_prompt(character_id: str):
    """Build the enhanced roleplay system prompt for a character."""
    character = _load_character(character_id)
    if not character:
        raise HTTPException(404, "Character not found")
    
    config = _load_config()
    
    # Convert CharacterCard to dict for _build_roleplay_prompt
    character_dict = character.model_dump()
    config_dict = config.model_dump()
    
    # Use the same prompt building logic as injection
    from .roleplay_injection import _build_roleplay_prompt as build_prompt
    full_prompt = build_prompt(character_dict, config_dict)
    
    return JSONResponse({
        "prompt": full_prompt,
        "character_name": character.name,
        "first_message": character.first_mes,
    })


__all__ = ["router"]
