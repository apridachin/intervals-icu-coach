import json
from typing import Any, Optional


def format_as_json(data: Any) -> str:
    return json.dumps(data, indent=2)


def output_data(data: Any, output_path: Optional[str] = None):
    content = format_as_json(data)

    if output_path:
        with open(output_path, "w") as f:
            f.write(content)
    else:
        print(content)