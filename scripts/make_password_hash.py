"""Print the hash for OPERATOR_PASSWORD_HASH.

The password is typed at a prompt or given on standard input, never as an argument.

    .venv/bin/python scripts/make_password_hash.py
"""

import getpass
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.common.auth.password_hash import hash_password


def _read_password() -> str:
    if sys.stdin.isatty():
        return getpass.getpass("Operator password: ")
    return sys.stdin.readline().removesuffix("\n").removesuffix("\r")


def main() -> int:
    if len(sys.argv) > 1:
        # The arguments are not echoed: one of them may be the password.
        print(
            "This script takes no arguments. Give the password on standard input.", file=sys.stderr
        )
        return 2
    password = _read_password()
    if not password:
        print("No password was given.", file=sys.stderr)
        return 1
    print(hash_password(password))
    return 0


if __name__ == "__main__":
    sys.exit(main())
