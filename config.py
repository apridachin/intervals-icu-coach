import os
from typing import Dict

from dotenv import load_dotenv


def load_config() -> Dict[str, str]:
    load_dotenv()

    return {
        "intervals_api_key": os.getenv("INTERVALS_API_KEY", ""),
        "intervals_athlete_id": os.getenv("INTERVALS_ATHLETE_ID", "0"),
        "out": os.getenv("INTERVALS_OUT", ""),

    }