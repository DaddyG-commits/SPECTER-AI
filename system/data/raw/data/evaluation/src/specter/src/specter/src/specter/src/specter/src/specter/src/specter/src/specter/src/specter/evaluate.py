import json
from pathlib import Path

from specter.inference import (
    load_engine,
    respond
)


def main():

    model, tokenizer, config = load_engine()

    test_file = Path(
        "data/evaluation/tests.jsonl"
    )

    if not test_file.exists():

        print(
            "Evaluation dataset not found."
        )

        return

    settings = config["inference"]

    with test_file.open(
        encoding="utf-8"
    ) as file:

        for line in file:

            if not line.strip():
                continue

            test = json.loads(line)

            answer = respond(
                model=model,
                tokenizer=tokenizer,
                prompt=test["prompt"],
                max_new_tokens=settings["max_new_tokens"],
                temperature=settings["temperature"],
                top_p=settings["top_p"]
            )

            expected = test.get(
                "expected_contains",
                ""
            )

            passed = (
                expected.lower() in answer.lower()
                if expected
                else None
            )

            print("\n" + "=" * 50)

            print(
                "PROMPT:",
                test["prompt"]
            )

            print(
                "RESPONSE:",
                answer
            )

            if passed is not None:

                print(
                    "TEST:",
                    "PASS" if passed else "FAIL"
                )


if __name__ == "__main__":
    main()
