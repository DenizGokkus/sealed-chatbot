from session import SessionState
from brain import answer
from codec import encode_surface

SAFEWORD = "zendaya"


def prompt_for_key() -> str:
    while True:
        key = input("Enter a keyword: ").strip()

        if not key:
            print("bot> key cannot be empty")
            continue

        return key


def main():
    state = SessionState()

    print("Sealed chatbot starting.")
    print("Type Ctrl+C to quit.")
    print()

    state.key = prompt_for_key()
    print("bot> seal armed")
    print()

    while True:
        msg = input("you> ").strip()

        if not msg:
            continue

        # zendaya toggles sealed mode on/off
        if msg.lower() == SAFEWORD.lower():
            state.sealed = not state.sealed

            if state.sealed:
                print("bot> seal on")
            else:
                print("bot> seal off")

            print()
            continue

        canonical = answer(msg).strip()

        if not canonical:
            canonical = "no answer returned."

        # keep punctuation stable for scrambling
        if canonical[-1] not in ".!?":
            canonical += "."

        if state.sealed:
            state.message_index += 1

            scrambled, stamp = encode_surface(
                surface_text=canonical,
                key=state.key,
                message_index=state.message_index
            )

            print("bot>", scrambled)
            print("    ", stamp)
            print()

        else:
            print("bot>", canonical)
            print()


if __name__ == "__main__":
    main()


    