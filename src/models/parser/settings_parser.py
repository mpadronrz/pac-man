import json
import sys
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field, ValidationError


class SettingsParser(BaseModel):
    """Data model for the game settings."""

    model_config = ConfigDict(extra="forbid")

    highscore_filename: str
    levels_quantity: int = Field(..., ge=1)
    width: int = Field(..., ge=10, le=40)
    height: int = Field(..., ge=10, le=40)
    lives: int = Field(..., ge=1)
    points_per_pacgum: int = Field(..., ge=0)
    points_per_super_pacgum: int = Field(..., ge=0)
    points_per_ghost: int = Field(..., ge=0)
    seed: int = Field(..., ge=0)
    level_max_time: int = Field(..., ge=1)


def file_parser(
    filename: str,
    fallback_filename: Optional[str] = "default_files/default_config.json",
) -> SettingsParser:
    """
    Reads the configuration file and parses it.
    Falls back to a default file if validation or reading fails.
    """
    try:
        with open(filename, "r", encoding="utf-8") as f:
            lines = [ln for ln in f if not ln.strip().startswith("#")]
            json_data = json.loads("".join(lines))
            return SettingsParser(**json_data)
    except (OSError, json.JSONDecodeError, ValidationError) as e:
        print(f"Warning: Failed to load {filename!r}. Reason: {e}")

        if fallback_filename and filename != fallback_filename:
            print(f"Falling back to {fallback_filename!r}...")
            return file_parser(fallback_filename, fallback_filename=None)

        print("Error: Fallback configuration also failed.")
        sys.exit(1)
