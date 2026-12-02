# SPDX-License-Identifier: MIT
"""Compare a regenerated output file with the shipped copy in results/.

Policy (also stated in README.md, ENVIRONMENT.txt, REPLAY_RECEIPT.md and the CI workflow):
1. Byte-for-byte equality passes outright (this is what the macOS release replay gave for every file).
2. Otherwise the two files are split into tokens (runs of non-space characters, with JSON punctuation ,:[]{}" as
   separators). The token sequences must have the same length; a token that is a decimal number printed with at most 12
   digits after the point in both files (the rounded floating-point columns) must agree within a relative tolerance of
   1e-9 (absolute 1e-12 near zero); every other token must be identical. This allows only for a platform printing a
   rounded floating-point column differently; integers, exact rationals, correctly rounded conversions printed in full,
   the theta enclosure, multiple-precision strings, labels and verdict lines are compared exactly.
No output prints interpreter, environment or timing fields, so none are excluded (results/interpreter.txt is a record of
the interpreter and is not compared). Usage: compare_outputs.py SHIPPED NEW. Exit 0 when the files agree, 1 otherwise.
No assert (same behaviour under python -O).
"""
import re
import sys

REL, ABS = 1e-9, 1e-12
NUM = re.compile(r'^[+-]?(\d+\.\d*|\.\d+|\d+)([eE][+-]?\d+)?$')


def FRAC(s):
    m = re.match(r'^[+-]?\d*\.(\d+)', s)
    return len(m.group(1)) if m else 0


def tokens(text):
    return [t for t in re.split(r'[\s,:\[\]{}"]+', text) if t]


def main(argv):
    old_b, new_b = open(argv[1], 'rb').read(), open(argv[2], 'rb').read()
    if old_b == new_b:
        print(f'outputs match byte for byte: {argv[2]} equals {argv[1]}')
        return 0
    a, b = tokens(old_b.decode('utf-8')), tokens(new_b.decode('utf-8'))
    if len(a) != len(b):
        print(f'COMPARISON FAILED: token counts differ ({len(a)} vs {len(b)})')
        return 1
    floats = 0
    for i, (x, y) in enumerate(zip(a, b)):
        if x == y:
            continue
        if NUM.match(x) and NUM.match(y) and '.' in x and '.' in y and max(FRAC(x), FRAC(y)) <= 12:
            fx, fy = float(x), float(y)
            if abs(fx - fy) <= max(ABS, REL * max(abs(fx), abs(fy))):
                floats += 1
                continue
        print(f'COMPARISON FAILED at token {i}: {x!r} vs {y!r}')
        return 1
    print(f'outputs match within the declared tolerance: {floats} floating-point tokens (at most 12 decimals) differ by at most 1e-9 relative; all other tokens identical')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
