from word_shuffle import tokenize, detokenize
from word_shuffle import scramble_tokens_wordwise, unscramble_tokens_wordwise
from letter_shuffle import scramble_tokens_letterwise, unscramble_tokens_letterwise


# ============================================================
# CODEC
# ============================================================
#
# This file combines both algorithms:
#
# ENCODE:
#   plain surface text
#   -> tokenize
#   -> letter shuffle inside words
#   -> word shuffle token order
#   -> detokenize
#   -> add public stamp
#
# DECODE:
#   scrambled text + stamp
#   -> tokenize
#   -> undo word shuffle
#   -> undo letter shuffle
#   -> detokenize
#
# Important:
# encode order and decode order must be opposites.
# ============================================================


VERSION = "v1"


# ------------------------------------------------------------
# Build the public stamp shown under each sealed message.
#
# Example:
# :v1:m1
# :v1:m7
# ------------------------------------------------------------
def make_stamp(message_index: int) -> str:
    return f":{VERSION}:m{message_index}"


# ------------------------------------------------------------
# Read the message index back from the stamp.
#
# Expected format:
# :v1:m7
#
# We only need the number after "m".
# ------------------------------------------------------------
def parse_stamp(stamp: str) -> int:
    parts = stamp.strip().split(":")
    last = parts[-1]

    if not last.startswith("m"):
        raise ValueError(f"Invalid stamp format: {stamp}")

    return int(last[1:])


# ------------------------------------------------------------
# Encode one surface sentence.
#
# Order matters:
# 1. tokenize
# 2. letter shuffle
# 3. word shuffle
# 4. rebuild text
# 5. stamp
# ------------------------------------------------------------
def encode_surface(surface_text: str, key: str, message_index: int) -> tuple[str, str]:
    tokens = tokenize(surface_text)

    # First mess up letters inside eligible words
    tokens = scramble_tokens_letterwise(tokens, key, message_index)

    # Then mess up the order of all tokens
    tokens = scramble_tokens_wordwise(tokens, key, message_index)

    scrambled_text = detokenize(tokens)
    stamp = make_stamp(message_index)

    return scrambled_text, stamp


# ------------------------------------------------------------
# Decode one scrambled sentence.
#
# Reverse order:
# 1. tokenize scrambled text
# 2. undo word shuffle
# 3. undo letter shuffle
# 4. rebuild text
# ------------------------------------------------------------
def decode_surface(scrambled_text: str, stamp: str, key: str) -> str:
    message_index = parse_stamp(stamp)

    tokens = tokenize(scrambled_text)

    # Undo token order first
    tokens = unscramble_tokens_wordwise(tokens, key, message_index)

    # Then restore letters inside words
    tokens = unscramble_tokens_letterwise(tokens, key, message_index)

    restored_text = detokenize(tokens)
    return restored_text


# ------------------------------------------------------------
# Automated full round-trip tests
# ------------------------------------------------------------
def run_tests():
    key = "zendeya"

    test_sentences = [
        "4. huge win for mathematics.",
        "doing machine stuff. nothing dramatic.",
        "cold enough to matter. wear a jacket.",
        "yeah. hand over the problem.",
        "cloudy weather. jacket helps.",
        "simple input. weird output. same recovery.",
        "machine answers first. nonsense comes after.",
        "python works. that is enough for now.",
        "this system scrambles words and letters.",
        "another sentence for testing the full codec.",
    ]

    total = 0
    passed = 0

    print("=" * 60)
    print("RUNNING FULL CODEC TESTS")
    print("=" * 60)

    for message_index in range(1, 11):
        for text in test_sentences:
            total += 1

            scrambled, stamp = encode_surface(text, key, message_index)
            restored = decode_surface(scrambled, stamp, key)

            ok = restored == text
            if ok:
                passed += 1
            else:
                print("FAILED TEST")
                print("MESSAGE INDEX:", message_index)
                print("ORIGINAL     :", text)
                print("SCRAMBLED    :", scrambled)
                print("STAMP        :", stamp)
                print("RESTORED     :", restored)
                print("-" * 60)

    print(f"PASSED {passed}/{total} TESTS")
    print("=" * 60)


# ------------------------------------------------------------
# Manual demo + tests
# ------------------------------------------------------------
if __name__ == "__main__":
    key = "zendeya"
    message_index = 1
    text = "4. huge win for mathematics."

    print("=" * 60)
    print("MANUAL FULL CODEC DEMO")
    print("=" * 60)

    print("ORIGINAL : ", text)

    scrambled, stamp = encode_surface(text, key, message_index)
    print("SCRAMBLED: ", scrambled)
    print("STAMP    : ", stamp)

    restored = decode_surface(scrambled, stamp, key)
    print("RESTORED : ", restored)
    print("MATCH    : ", restored == text)
    print()

    run_tests()