# How often does causal-set growth look like percolation after a cosmic bounce?

Author: Anonymous. Text CC0-1.0; code MIT. Unrefereed research candidate.

DOI: [10.5281/zenodo.24748076](https://doi.org/10.5281/zenodo.24748076) (this version, 0.1.0-candidate; all versions:
[10.5281/zenodo.24748075](https://doi.org/10.5281/zenodo.24748075)). Code: https://github.com/ipitchford/causal-set-growth-percolation-density.

## What this is about

Causal-set theory models spacetime as a discrete set of events with a "can influence" order. In the classical sequential
growth models of Rideout and Sorkin, events are born one at a time, and each newborn chooses which earlier events lie in
its past, with probabilities set by an infinite list of numbers called couplings. The simplest case, transitive
percolation, has one parameter: each earlier event is chosen independently with probability p.

A *post* is an event that everything before it precedes and everything after it follows: a model of a cosmic bounce.
After a post with n ancestors the universe grows again under renormalised couplings. In 2001 Martín, O'Connor, Rideout
and Sorkin showed that these renormalised couplings need not settle down, and conjectured that, for almost every possible
number of ancestors n, they nevertheless look like those of some percolation law.

## What is shown

- The conjecture holds, with the sharp rate: at most O(log N) of the first N ancestor counts are exceptional for any fixed
  test, and a strictly positive model attains this order.
- Whole finite histories: summed over the first N ancestor counts, the total-variation error between the growth law of
  the first H births after the post and percolation is at most 27 H^3 [1 + log(N+H)], for every coupling sequence.
- Realised posts: in any realisation, few posts are exceptional; under a lower bound on coupling ratios a positive
  fraction of any prescribed sequence of indices are posts.
- An observable exception: in one strictly positive model, the interval between consecutive posts at specified exceptional
  posts is a four-element diamond with limiting frequency 15.44%, while no percolation law (or mixture) exceeds 8.192%.
- Complex (quantum) growth: a phase-energy condition gives amplitude measures on infinite histories with indefinitely
  winding phases; the whole future of a late post approaches percolation; interference can cancel a unique origin at any
  prescribed birth.

Limits: these are statements about specified mathematical models; the effective percolation parameter need not converge;
the optimal window exponent and post sampling without a ratio bound are open; nothing here is an observational prediction.

## Files

- `manuscript.tex`, `manuscript.pdf`, figures `sharpness.pdf`, `epoch-diamond.pdf`: the paper (build: `pdflatex manuscript.tex` twice).
- `supplement/cooling-note.tex`, `.pdf`: Supplement S1, a model with infinitely many posts of vanishing density.
- `code/`: exact checks (standard library unless noted); `results/`: their archived outputs; `code/requirements.txt`.
- Records: `AI_INDEX.md` (machine-oriented map of claims and evidence), `REVIEW_SUMMARY.md` (internal review),
  `PRIOR_ART.md` and `RESEARCH_GATES.json` (positioning and searches), `REPLAY_RECEIPT.md` and `ENVIRONMENT.txt` (release
  replay and comparison policy), `refs.bib`, `CITATION.cff`, `LICENSE.md`, `MANIFEST.sha256`; CI in `.github/workflows/replay.yml`.

## Reproduce (about ten seconds)

From `code/`, with uv:

    W() { uv run --python 3.12 --with mpmath==1.3.0 --with matplotlib==3.10.8 --with numpy==2.3.5 python3 -I -O "$@"; }
    W independent.py   > ../results/independent_results.json
    W audit_checks.py  > ../results/audit_checks.txt
    W diamond.py --plot ../epoch-diamond.pdf > ../results/diamond.txt
    W reproduce.py --plot ../sharpness.pdf   > ../results/reproduce.json
    W check_cosmic.py  > ../results/check_cosmic.txt
    W window_check.py  > ../results/window_check.txt

Every script exits non-zero on any failed check (the checks are not `assert` statements, so they also run under `-O`).
The finite checks test algebra, constants and indexing; the asymptotic statements rest on the proofs in the paper.

Comparison policy (also in CI, `ENVIRONMENT.txt` and `REPLAY_RECEIPT.md`): regenerated outputs are compared with
`results/` by `tools/compare_outputs.py`, byte for byte first; only if a platform prints a rounded floating-point column
differently are numeric tokens printed with at most 12 decimals compared with a declared relative tolerance of 1e-9;
every other token (integers, rationals, full-precision conversions, the theta enclosure) is compared exactly.
No output prints interpreter, environment or timing fields (the interpreter is recorded separately in
`results/interpreter.txt`, which is not compared). The macOS release replay matched byte for byte.
