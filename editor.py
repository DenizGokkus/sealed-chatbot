from codec import decode_surface


# ============================================================
# EDITOR / UNFUCKER
# ============================================================
#
# Paste:
# - scrambled text
# - stamp
# - key
#
# Get back:
# - restored sealed voice sentence
# ============================================================


def main():
    print("Paste the scrambled text, stamp, and key.")
    print()

    scrambled = input("scrambled> ").strip()
    stamp = input("stamp> ").strip()
    key = input("key> ").strip()

    restored = decode_surface(scrambled, stamp, key)

    print()
    print("restored>", restored)


if __name__ == "__main__":
    main()