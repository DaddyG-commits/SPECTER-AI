from pathlib import Path

INSTRUCTIONS_PATH = Path("system/instructions.txt")


def load_system_instructions(path=INSTRUCTIONS_PATH):
    if not path.exists():
        raise FileNotFoundError(
            f"Instruction file not found: {path}"
        )

    return path.read_text(
        encoding="utf-8"
    ).strip()


def build_messages(
    user_text,
    history=None,
    system_text=None
):
    messages = [
        {
            "role": "system",
            "content": system_text or load_system_instructions()
        }
    ]

    if history:
        messages.extend(history)

    messages.append({
        "role": "user",
        "content": user_text
    })

    return messages
