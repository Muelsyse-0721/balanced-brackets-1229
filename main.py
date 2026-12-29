#!/usr/bin/env python3
"""Balanced brackets checker.

Reads the single input file in /input (named <id>.in) and writes one
verdict per line to /output/<id>.out: the lowercase word "true" when the
line's brackets are balanced and properly nested, otherwise "false".

Rules implemented:
- Only the six characters ( ) [ ] { } count; every other character is
  ignored entirely, wherever it stands.
- A line ends at an LF and nowhere else. Every line ends with an LF,
  the last one too; an empty last line therefore ends the file with
  two LFs and still gets its own verdict.
- An empty line, or a line holding no bracket at all, is balanced.
- A closer with nothing open, an opener left open, or crossing kinds
  such as ([)] make the line unbalanced.

The file is processed as raw bytes. The six bracket characters are
ASCII, and no byte of a multi-byte UTF-8 sequence can equal an ASCII
byte, so scanning bytes gives exactly the same verdicts as scanning
decoded text while staying immune to BOMs, NULs, emoji and every
other script. It also avoids Python's text-mode line splitting,
which would wrongly break lines at VT, FF, U+0085, U+2028 and U+2029.
"""

import os
import sys

# Byte values of the six bracket characters.
OPEN_PAREN = 0x28    # (
CLOSE_PAREN = 0x29   # )
OPEN_SQUARE = 0x5B   # [
CLOSE_SQUARE = 0x5D  # ]
OPEN_CURLY = 0x7B    # {
CLOSE_CURLY = 0x7D   # }

OPENERS = frozenset((OPEN_PAREN, OPEN_SQUARE, OPEN_CURLY))
MATCHING_OPENER = {
    CLOSE_PAREN: OPEN_PAREN,
    CLOSE_SQUARE: OPEN_SQUARE,
    CLOSE_CURLY: OPEN_CURLY,
}

TRUE = b"true\n"
FALSE = b"false\n"


def solve(data: bytes) -> bytes:
    """Return the verdict file content for the whole input file.

    One pass over the bytes: an LF ends the current line and emits its
    verdict, resetting the stack. Splitting the data into lines first
    would allocate a bytes object per line (up to 500,000 of them);
    scanning in place avoids that and keeps a trailing empty line,
    whose terminating LF is simply the file's last byte.
    """
    if not data:
        return b""
    out = []
    stack = []
    balanced = True
    for byte in data:
        if byte == 0x0A:  # LF: the only line terminator
            out.append(TRUE if balanced and not stack else FALSE)
            stack.clear()
            balanced = True
        elif not balanced:
            continue  # verdict already false; just find the LF
        elif byte in OPENERS:
            stack.append(byte)
        elif byte in MATCHING_OPENER:
            if not stack or stack.pop() != MATCHING_OPENER[byte]:
                balanced = False
    if not data.endswith(b"\n"):
        # The brief promises a trailing LF; if one is missing, the
        # unterminated tail is still a line and gets its verdict.
        out.append(TRUE if balanced and not stack else FALSE)
    return b"".join(out)


def find_input() -> tuple[str, str]:
    """Locate the input file and the matching output path."""
    if len(sys.argv) >= 3:
        # Local testing convenience; the grader passes no arguments.
        return sys.argv[1], sys.argv[2]
    # The grader hands over /input and /output; grade-local on a
    # developer machine points these variables at its own directories.
    input_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    names = sorted(os.listdir(input_dir))
    inputs = [name for name in names if name.endswith(".in")]
    name = inputs[0] if inputs else names[0]
    stem = name[:-3] if name.endswith(".in") else name
    os.makedirs(output_dir, exist_ok=True)
    return os.path.join(input_dir, name), os.path.join(output_dir, stem + ".out")


def main() -> int:
    in_path, out_path = find_input()
    with open(in_path, "rb") as handle:
        data = handle.read()
    result = solve(data)
    with open(out_path, "wb") as handle:
        handle.write(result)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
