"""Error type carrying an exit code and readable messages (no tracebacks for users)."""

from __future__ import annotations


class KitError(Exception):
    """exit_code 1 = an executed validation failed, 2 = invalid input or unsupported."""

    def __init__(self, exit_code: int, messages: list[str]):
        super().__init__("; ".join(messages))
        self.exit_code = exit_code
        self.messages = list(messages)
