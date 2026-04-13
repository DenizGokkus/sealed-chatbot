import math


# ============================================================
# KEYED AFFINE LETTER PERMUTATION
# ============================================================
#
# What this file does:
# 1. Take one word
# 2. Build a reversible letter-position permutation from:
#    - the session key
#    - the message index
#    - the token index
# 3. Scramble the letters
# 4. Restore the original later
#
# This file only handles LETTERS INSIDE WORDS.
# It does NOT change word order.
# ============================================================


# ------------------------------------------------------------
# Turn the key string into one deterministic integer.
# Same key -> same number every time.
# ------------------------------------------------------------
def key_digest(key: str) -> int:
    return sum((i + 1) * ord(ch) for i, ch in enumerate(key))


# ------------------------------------------------------------
# Find modular inverse of a mod n.
#
# We want x such that:
#     (a * x) % n == 1
#
# This is needed to reverse the affine permutation.
#
# This is brute force, but fine for short word lengths.
# ------------------------------------------------------------
def mod_inverse(a: int, n: int) -> int:
    for x in range(1, n):
        if (a * x) % n == 1:
            return x
    raise ValueError(f"No modular inverse for a={a}, n={n}")


# ------------------------------------------------------------
# Decide whether a token should be letter-scrambled.
#
# Rules for v1:
# - must be all letters
# - must have length >= 5
#
# So:
# "cloudy"      -> yes
# "math"        -> no
# "4"           -> no
# "."           -> no
# "jacket"      -> yes
# ------------------------------------------------------------
def is_scramble_candidate(token: str) -> bool:
    return token.isalpha() and len(token) >= 5


# ------------------------------------------------------------
# Pick affine parameters (a, b) for this word.
#
# Formula:
# - depends on key
# - depends on which message this is
# - depends on which token this is
#
# We need:
# - a must be coprime with n
# - b can be any valid offset in [0, n-1]
#
# If n = word length, then the permutation is:
# output[j] = input[(a*j + b) % n]
# ------------------------------------------------------------
def get_affine_params(key: str, message_index: int, token_index: int, n: int) -> tuple[int, int]:
    K = key_digest(key)

    # Base number from all inputs
    base = K + 131 * message_index + 17 * token_index

    # Build a list of all valid a values
    # Valid means gcd(a, n) == 1
    coprimes = [x for x in range(1, n) if math.gcd(x, n) == 1]

    # Pick one valid a from the list
    a = coprimes[base % len(coprimes)]

    # Pick b as a simple offset
    b = (base // n) % n

    return a, b


# ------------------------------------------------------------
# Scramble one word.
#
# If the word does not qualify, return it unchanged.
#
# Mapping:
# encoded[j] = original[(a*j + b) % n]
#
# That means:
# - output position j pulls from a position in the original word
# ------------------------------------------------------------
def scramble_word(word: str, key: str, message_index: int, token_index: int) -> str:
    if not is_scramble_candidate(word):
        return word

    n = len(word)
    a, b = get_affine_params(key, message_index, token_index, n)

    chars = list(word)
    encoded = [""] * n

    for j in range(n):
        encoded[j] = chars[(a * j + b) % n]

    return "".join(encoded)


# ------------------------------------------------------------
# Restore one scrambled word.
#
# To reverse:
# - compute same a and b
# - compute modular inverse of a
#
# Reverse mapping:
# original[i] = encoded[(a_inv * (i - b)) % n]
# ------------------------------------------------------------
def unscramble_word(word: str, key: str, message_index: int, token_index: int) -> str:
    if not is_scramble_candidate(word):
        return word

    n = len(word)
    a, b = get_affine_params(key, message_index, token_index, n)
    a_inv = mod_inverse(a, n)

    chars = list(word)
    original = [""] * n

    for i in range(n):
        original[i] = chars[(a_inv * (i - b)) % n]

    return "".join(original)


# ------------------------------------------------------------
# Apply letter scrambling to every eligible token in a token list.
#
# Tokens that do not qualify remain unchanged.
# ------------------------------------------------------------
def scramble_tokens_letterwise(tokens: list[str], key: str, message_index: int) -> list[str]:
    out = []

    for token_index, token in enumerate(tokens):
        out.append(scramble_word(token, key, message_index, token_index))

    return out


# ------------------------------------------------------------
# Reverse letter scrambling for every eligible token in a token list.
# ------------------------------------------------------------
def unscramble_tokens_letterwise(tokens: list[str], key: str, message_index: int) -> list[str]:
    out = []

    for token_index, token in enumerate(tokens):
        out.append(unscramble_word(token, key, message_index, token_index))

    return out


# ------------------------------------------------------------
# Automated tests for word-level scramble/restore
# ------------------------------------------------------------
def run_tests():
    key = "zendeya"
    test_words = [
        "huge",         # too short -> unchanged
        "cloudy",
        "jacket",
        "mathematics",
        "doing",
        "stuff",
        "dramatic",
        "alpha",
        "beta",         # too short -> unchanged
        "machine",
        "python",
        "problem",
        "simple",
        "weird",
        "token",
    ]

    total = 0
    passed = 0

    print("=" * 60)
    print("RUNNING LETTER TESTS")
    print("=" * 60)

    for message_index in range(1, 11):
        for token_index, word in enumerate(test_words):
            total += 1

            scrambled = scramble_word(word, key, message_index, token_index)
            restored = unscramble_word(scrambled, key, message_index, token_index)

            ok = restored == word
            if ok:
                passed += 1
            else:
                print("FAILED TEST")
                print("MESSAGE INDEX:", message_index)
                print("TOKEN INDEX  :", token_index)
                print("ORIGINAL     :", word)
                print("SCRAMBLED    :", scrambled)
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

    test_words = [
        "huge",
        "cloudy",
        "jacket",
        "mathematics",
        "doing",
        "stuff",
        "dramatic",
    ]

    print("=" * 60)
    print("MANUAL LETTER DEMO")
    print("=" * 60)

    for token_index, word in enumerate(test_words):
        scrambled = scramble_word(word, key, message_index, token_index)
        restored = unscramble_word(scrambled, key, message_index, token_index)

        print(f"WORD      : {word}")
        print(f"SCRAMBLED : {scrambled}")
        print(f"RESTORED  : {restored}")
        print(f"MATCH     : {restored == word}")
        print("-" * 30)

    print()
    run_tests()