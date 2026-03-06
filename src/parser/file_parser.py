import sys
import json


def file_parser(filename: str) -> None:
    """
    jajaja
    """
    try:
        with open(filename, "r", encoding="utf-8") as f:
            valid_lines = [l for l in f if not l.strip().startswith("#")]
            
    except OSError as e:
        print(f"Error opening configuration file {filename!r}: {e.strerror}")
        sys.exit(1)
    