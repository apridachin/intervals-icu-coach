import os
from typing import Dict

from dotenv import load_dotenv


def load_config(env_file: str) -> Dict[str, str]:
    if os.path.exists(env_file):
        load_dotenv(env_file)

    return {
        "api_key": os.getenv("INTERVALS_API_KEY", ""),
        "athlete_id": os.getenv("INTERVALS_ATHLETE_ID", "0"),
        "out": os.getenv("INTERVALS_OUT", ""),
    }