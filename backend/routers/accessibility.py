"""Accessibility settings API."""

from fastapi import APIRouter

router = APIRouter(prefix="/api/accessibility", tags=["accessibility"])


@router.get("/profiles")
async def list_profiles():
    """Return available disability profiles."""
    return {
        "profiles": [
            {
                "id": "blind",
                "label": "Blind / Low Vision",
                "features": ["voice_navigation", "tts", "screen_reader_mode"],
            },
            {
                "id": "deaf",
                "label": "Deaf / Hard of Hearing",
                "features": ["visual_alerts", "vibration_feedback", "high_contrast"],
            },
            {
                "id": "mobility",
                "label": "Mobility Impaired",
                "features": ["wheelchair_routing", "elevator_only", "curb_cuts"],
            },
            {
                "id": "none",
                "label": "No specific needs",
                "features": [],
            },
        ]
    }


@router.get("/settings/{profile_id}")
async def get_profile_settings(profile_id: str):
    """Return recommended accessibility settings for a given profile."""
    defaults = {
        "blind": {
            "tts_enabled": True,
            "tts_rate": 0.95,
            "high_contrast": False,
            "vibration": True,
            "voice_commands": True,
        },
        "deaf": {
            "tts_enabled": False,
            "tts_rate": 1.0,
            "high_contrast": True,
            "vibration": True,
            "voice_commands": False,
        },
        "mobility": {
            "tts_enabled": False,
            "tts_rate": 1.0,
            "high_contrast": False,
            "vibration": True,
            "voice_commands": False,
        },
        "none": {
            "tts_enabled": False,
            "tts_rate": 1.0,
            "high_contrast": False,
            "vibration": False,
            "voice_commands": False,
        },
    }
    return defaults.get(profile_id, defaults["none"])
