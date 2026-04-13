import re


# ============================================================
# JOSEPHUS-FIBONACCI WORD SHUFFLE
# ============================================================
#
# What this file does:
# 1. Split a sentence into tokens (words + punctuation)
# 2. Build a weird shuffle order using:
#    - the session key
#    - the message index
#    - Fibonacci numbers
#    - Josephus-style elimination
# 3. Reorder the tokens using that order
# 4. Restore the original sentence later using the same order
#
# This file only handles WORD ORDER.
# It does NOT scramble letters inside words yet.
# ============================================================


# ------------------------------------------------------------
# Turn the key string into one deterministic integer.
# Same key -> same number every time.
#
# Example:
# key = "zendeya"
# produces one fixed integer.
# ------------------------------------------------------------
def key_digest(key: str) -> int:
    return sum((i + 1) * ord(ch) for i, ch in enumerate(key))


# ------------------------------------------------------------
# Build the first n Fibonacci numbers.
#
# Example:
# n = 1 -> [1]
# n = 2 -> [1, 1]
# n = 5 -> [1, 1, 2, 3, 5]
# ------------------------------------------------------------
def fib_sequence(n: int) -> list[int]:
    if n <= 0:
        return []
    if n == 1:
        return [1]

    fib = [1, 1]
    while len(fib) < n:
        fib.append(fib[-1] + fib[-2])
    return fib[:n]


# ------------------------------------------------------------
# Split text into tokens.
#
# Example:
# "4. huge win for mathematics."
#
# becomes:
# ["4", ".", "huge", "win", "for", "mathematics", "."]
#
# We keep punctuation as separate tokens so it can also be moved.
# ------------------------------------------------------------
def tokenize(text: str) -> list[str]:
    return re.findall(r"\w+|[^\w\s]", text, re.UNICODE)


# ------------------------------------------------------------
# Rebuild text from tokens.
#
# Rule:
# - punctuation gets attached to the previous token
# - normal words get a space before them
#
# Example:
# ["4", ".", "huge", "win"]
#
# becomes:
# "4. huge win"
# ------------------------------------------------------------
def detokenize(tokens: list[str]) -> str:
    out = []

    for i, token in enumerate(tokens):
        if i == 0:
            out.append(token)
            continue

        # No space before punctuation
        if token in {".", ",", "!", "?", ":", ";"}:
            out.append(token)
        else:
            out.append(" " + token)

    return "".join(out)


# ------------------------------------------------------------
# Core algorithm:
# Build the shuffle order using Josephus-style elimination.
#
# Idea:
# - Imagine token positions in a circle
# - Move forward by some step
# - Remove one position
# - Repeat
#
# The order in which positions are removed becomes the shuffle map.
#
# Inputs:
# - length: how many tokens exist
# - key: session key, like "zendeya"
# - message_index: which sealed message this is in the conversation
#
# Output:
# - list of original token indices in the order they will appear
#   in the scrambled sentence
#
# Example output:
# [6, 4, 3, 1, 0, 5, 2]
#
# Meaning:
# scrambled[0] = original[6]
# scrambled[1] = original[4]
# scrambled[2] = original[3]
# etc.
# ------------------------------------------------------------
def josephus_order(length: int, key: str, message_index: int) -> list[int]:
    if length <= 0:
        return []

    # Key becomes a deterministic integer
    K = key_digest(key)

    # Fibonacci numbers affect step sizes
    fib = fib_sequence(length)

    # Start with all original token positions
    remaining = list(range(length))

    # Final order of removed positions
    order = []

    # Starting position in the circular list
    cursor = (K + 31 * message_index) % length

    # Round counter
    r = 0

    while remaining:
        m = len(remaining)

        # Step formula
        # +1 so the step is never zero
        step = 1 + ((fib[r] + (K % 11) + message_index + 3 * r) % m)

        # Move in the circular list
        cursor = (cursor + step - 1) % m

        # Remove that position and store it
        order.append(remaining.pop(cursor))
        r += 1

        # Keep cursor valid if elements remain
        if remaining:
            cursor %= len(remaining)

    return order


# ------------------------------------------------------------
# Apply the word-order permutation.
#
# Example:
# tokens = ["4", ".", "huge", "win"]
# order  = [2, 0, 3, 1]
#
# result = ["huge", "4", "win", "."]
# ------------------------------------------------------------
def scramble_tokens_wordwise(tokens: list[str], key: str, message_index: int) -> list[str]:
    if not tokens:
        return []

    order = josephus_order(len(tokens), key, message_index)
    return [tokens[i] for i in order]


# ------------------------------------------------------------
# Reverse the word-order permutation.
#
# If scramble used:
# order = [2, 0, 3, 1]
#
# then:
# scrambled[0] came from original[2]
# scrambled[1] came from original[0]
#
# so we place them back into those original slots.
# ------------------------------------------------------------
def unscramble_tokens_wordwise(tokens: list[str], key: str, message_index: int) -> list[str]:
    if not tokens:
        return []

    order = josephus_order(len(tokens), key, message_index)

    restored = [""] * len(tokens)

    for scrambled_index, original_index in enumerate(order):
        restored[original_index] = tokens[scrambled_index]

    return restored


# ------------------------------------------------------------
# Convenience wrapper:
# text -> tokenize -> scramble token order -> rebuild text
# ------------------------------------------------------------
def scramble_text(text: str, key: str, message_index: int) -> str:
    tokens = tokenize(text)
    scrambled = scramble_tokens_wordwise(tokens, key, message_index)
    return detokenize(scrambled)


# ------------------------------------------------------------
# Convenience wrapper:
# text -> tokenize -> restore token order -> rebuild text
# ------------------------------------------------------------
def unscramble_text(text: str, key: str, message_index: int) -> str:
    tokens = tokenize(text)
    restored = unscramble_tokens_wordwise(tokens, key, message_index)
    return detokenize(restored)


# ------------------------------------------------------------
# Simple test runner
#
# What it checks:
# - tokenize/detokenize is stable enough
# - scramble/unscramble returns the original sentence exactly
# ------------------------------------------------------------
def run_tests():
    key = "zendeya"

    test_sentences = [
        "4. huge win for mathematics.",
        "doing machine stuff. nothing dramatic.",
        "cold enough to matter. wear a jacket.",
        "yeah. hand over the problem.",
        "cloudy weather. jacket helps.",
        "this is a test.",
        "another small sentence for testing.",
        "python works. that is enough for now.",
        "simple input. weird output. same recovery.",
        "we shuffle words, then undo the damage.",
    ]

    total = 0
    passed = 0

    print("=" * 60)
    print("RUNNING TESTS")
    print("=" * 60)

    for message_index in range(1, 11):
        for text in test_sentences:
            total += 1

            scrambled = scramble_text(text, key, message_index)
            restored = unscramble_text(scrambled, key, message_index)

            ok = restored == text
            if ok:
                passed += 1
            else:
                print("FAILED TEST")
                print("MESSAGE INDEX:", message_index)
                print("ORIGINAL     :", text)
                print("SCRAMBLED    :", scrambled)
                print("RESTORED     :", restored)
                print("-" * 60)

    print(f"PASSED {passed}/{total} TESTS")
    print("=" * 60)


# ------------------------------------------------------------
# Manual demo + automated tests
# ------------------------------------------------------------
if __name__ == "__main__":
    key = "zendeya"
    message_index = 1
    text = "4. huge win for mathematics."

    print("=" * 60)
    print("MANUAL DEMO")
    print("=" * 60)

    print("ORIGINAL : ", text)

    tokens = tokenize(text)
    print("TOKENS   : ", tokens)

    order = josephus_order(len(tokens), key, message_index)
    print("ORDER    : ", order)

    scrambled = scramble_text(text, key, message_index)
    print("SCRAMBLED: ", scrambled)

    restored = unscramble_text(scrambled, key, message_index)
    print("RESTORED : ", restored)

    print("MATCH    : ", restored == text)
    print()

    run_tests()