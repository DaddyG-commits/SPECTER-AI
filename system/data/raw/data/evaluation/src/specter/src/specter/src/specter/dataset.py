import argparse
import json
from pathlib import Path

VALID_ROLES = {
    "system",
    "user",
    "assistant"
}


def validate_jsonl(path):

    count = 0

    with path.open(
        "r",
        encoding="utf-8"
    ) as file:

        for line_number, line in enumerate(
            file,
            start=1
        ):

            if not line.strip():
                continue

            try:
                record = json.loads(line)

            except json.JSONDecodeError as error:
                raise ValueError(
                    f"Invalid JSON on line {line_number}"
                ) from error

            messages = record.get("messages")

            if not isinstance(messages, list):
                raise ValueError(
                    f"Line {line_number}: "
                    "messages must be a list"
                )

            if not messages:
                raise ValueError(
                    f"Line {line_number}: "
                    "messages cannot be empty"
                )

            for message in messages:

                if message.get("role") not in VALID_ROLES:
                    raise ValueError(
                        f"Line {line_number}: "
                        "invalid message role"
                    )

                if not isinstance(
                    message.get("content"),
                    str
                ):
                    raise ValueError(
                        f"Line {line_number}: "
                        "content must be a string"
                    )

            count += 1

    print(f"Validated {count} records.")

    return count


if __name__ == "__main__":

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--input",
        default="data/raw/instructions.jsonl"
    )

    args = parser.parse_args()

    validate_jsonl(Path(args.input))
