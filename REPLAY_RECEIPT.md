# Replay receipt (release 0.1.0-candidate, 2 December 2026)

Replayed by the Evidence Press publication agent from a fresh copy of the approved candidate (before the DOI line was
added to the title page; code and results are byte-identical to the shipped files), working directory = `code/`, on one
CPU of a macOS arm64 host. Environment and comparison policy: `ENVIRONMENT.txt`.
Interpreter printed inside the run: CPython 3.12.11 (uv-managed); mpmath 1.3.0, matplotlib 3.10.8, numpy 2.3.5.

| Run (`python3 -I -B -O`) | Exit | Comparison with `results/` |
|---|---|---|
| `independent.py > independent_results.json` | 0 | byte-identical |
| `audit_checks.py > audit_checks.txt` | 0 | byte-identical |
| `diamond.py > diamond.txt` | 0 | byte-identical (0.1544423180749142 < theta < 0.1544423180749143) |
| `reproduce.py > reproduce.json` | 0 | byte-identical |
| `check_cosmic.py > check_cosmic.txt` | 0 | byte-identical (729 / 10,509 / 3,645 / 96 checks; shape witness 0.2130 at K = 1024) |
| `window_check.py > window_check.txt` | 0 | byte-identical (ALL CHECKS PASSED) |

Negative controls (copies of the programs, each with one exact change; run under `-O`):

| Change | Result |
|---|---|
| `diamond.py`: normaliser `18**d - 513` -> `18**d - 500` | exit 1, `CHECK FAILED` |
| `window_check.py`: summed-bound constant `27` -> `1e-5` | exit 1, `CHECK FAILED: finite_support_gap: summed bound` |
| `check_cosmic.py`: percolation ceiling `F(3, 25)` -> `F(3, 10)` in the shape witness | exit 1, `CHECK FAILED: shape witness within 2^-(h-1) of 16/75` |
| `tools/compare_outputs.py`: one digit of the theta enclosure changed (CI) | exit 1, `COMPARISON FAILED` |

The comparison policy is byte-for-byte, with a declared relative tolerance of 1e-9 only for rounded floating-point
columns (at most 12 decimals) if a platform prints one differently; each negative control is an exact change larger
than that tolerance. Figures were not regenerated; the shipped figures are the approved ones. This is a producer replay,
not independent reproduction.
