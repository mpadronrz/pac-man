import json
import sys

from pydantic import BaseModel, ConfigDict, Field, ValidationError


class SettingsParser(BaseModel):
    """Data model for the game settings."""

    model_config = ConfigDict(extra="forbid")

    highscore_filename: str
    levels_quantity: int = Field(..., ge=1)
    width: int = Field(..., ge=10)
    height: int = Field(..., ge=10)
    lives: int = Field(..., ge=1)
    points_per_pacgum: int = Field(..., ge=0)
    points_per_super_pacgum: int = Field(..., ge=0)
    points_per_ghost: int = Field(..., ge=0)
    seed: int = Field(..., ge=0)
    level_max_time: int = Field(..., ge=1)


def file_parser(filename: str) -> SettingsParser:
    """
    Reads the configuration file, ignoring comments, and parses it.
    """
    try:
        with open(filename, "r", encoding="utf-8") as f:
            lines = [ln for ln in f if not ln.strip().startswith("#")]
            json_data = json.loads("".join(lines))
            return SettingsParser(**json_data)
    except OSError as e:
        err = e.strerror
        print(f"Error opening configuration file {filename!r}: {err}")
        sys.exit(1)
    except json.JSONDecodeError as e:
        print(f"Error parsing JSON in {filename!r}: {e.msg}")
        sys.exit(1)
    except ValidationError as e:
        print(f"Validation error in {filename!r}:\n{e}")
        sys.exit(1)
