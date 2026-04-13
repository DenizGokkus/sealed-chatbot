# ============================================================
# SESSION
# ============================================================
#
# Holds the live conversation state.
#
# key           -> first message of the conversation
# sealed        -> whether answers are scrambled or plain
# message_index -> counts sealed replies so the stamp changes
# ============================================================


class SessionState:
    def __init__(self):
        self.key = None          # session key, set by first user message
        self.sealed = True       # sealed mode starts ON
        self.message_index = 0   # counts only sealed replies