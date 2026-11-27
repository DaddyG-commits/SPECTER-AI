import json
import tempfile

from pathlib import Path

from specter.dataset import validate_jsonl


def test_valid_dataset():

    with tempfile.TemporaryDirectory() as temp:

        file_path = Path(temp) / "test.jsonl"

        record = {
            "messages": [
                {
                    "role": "user",
                    "content": "Hello"
                },
                {
                    "role": "assistant",
                    "content": "Hello there."
                }
            ]
        }

        file_path.write_text(
            json.dumps(record) + "\n",
            encoding="utf-8"
        )

        assert validate_jsonl(file_path) == 1
