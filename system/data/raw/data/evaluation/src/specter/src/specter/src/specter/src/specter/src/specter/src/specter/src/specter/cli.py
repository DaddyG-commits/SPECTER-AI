from specter.inference import (
    load_engine,
    respond
)

from specter.memory import read_notes


def main():

    model, tokenizer, config = load_engine()

    print("=" * 50)
    print(" SPECTER AI")
    print(" Local AI Assistant")
    print("=" * 50)

    print("Type /exit to quit.")
    print("Type /clear to clear conversation history.")
    print("Type /memory to view local notes.")

    history = []

    while True:

        prompt = input(
            "\nYou> "
        ).strip()

        if not prompt:
            continue

        if prompt.lower() in {
            "/exit",
            "exit",
            "quit"
        }:
            break

        if prompt == "/clear":

            history = []

            print(
                "Conversation history cleared."
            )

            continue

        if prompt == "/memory":

            print(
                read_notes() or "No local notes."
            )

            continue

        settings = config["inference"]

        answer = respond(
            model=model,
            tokenizer=tokenizer,
            prompt=prompt,
            history=history,
            max_new_tokens=settings["max_new_tokens"],
            temperature=settings["temperature"],
            top_p=settings["top_p"]
        )

        print(
            "\nSPECTER> " + answer
        )

        history.extend([
            {
                "role": "user",
                "content": prompt
            },
            {
                "role": "assistant",
                "content": answer
            }
        ])


if __name__ == "__main__":
    main()
