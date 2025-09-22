import os
from typing import Dict

from dotenv import load_dotenv


def load_config() -> Dict[str, str]:
    load_dotenv()

    return {
        "intervals_api_key": os.getenv("INTERVALS_API_KEY", None),
        "intervals_athlete_id": os.getenv("INTERVALS_ATHLETE_ID", None),
        "openai_api_key": os.getenv("OPENAI_API_KEY", None),
        "out": os.getenv("INTERVALS_OUT", ""),

    }