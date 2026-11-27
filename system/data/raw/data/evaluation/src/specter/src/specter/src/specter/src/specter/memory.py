from pathlib import Path
import yaml

CONFIG_PATH = Path("config.yaml")


def get_memory_path():

    config = yaml.safe_load(
        CONFIG_PATH.read_text(
            encoding="utf-8"
        )
    )

    return Path(
        config["memory"]["file"]
    )


def read_notes():

    path = get_memory_path()

    if not path.exists():
        return ""

    return path.read_text(
        encoding="utf-8"
    )


def append_note(note):

    path = get_memory_path()

    path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    with path.open(
        "a",
        encoding="utf-8"
    ) as file:

        file.write(
            note.strip() + "\n"
        )


def clear_notes():

    path = get_memory_path()

    if path.exists():
        path.write_text(
            "",
            encoding="utf-8"
        )
