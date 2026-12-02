# AI index: How often does causal-set growth look like percolation after a cosmic bounce? (v0.1.0-candidate)

Machine-oriented map of claims, evidence and limits. Human readers should start with [README.md](README.md) ("What
this is about") and the paper [manuscript.pdf](manuscript.pdf) (source [manuscript.tex](manuscript.tex); Section 1
states the problem, why it matters, what was known, what is new, the idea of the proof and a roadmap with a notation
table; Section 8 states the scope and open problems; the unnumbered section "Computational materials and provenance"
describes the checks, the literature search and the AI-use statement). Supplement S1:
[supplement/cooling-note.pdf](supplement/cooling-note.pdf) (source [supplement/cooling-note.tex](supplement/cooling-note.tex)).
DOI 10.5281/zenodo.24748076 (concept 10.5281/zenodo.24748075).
Status: unrefereed candidate; internal AI-assisted review (Claude review panel; Codex gpt-6-astra adversarial review and
proof audit), exact computational checks and clean replays only.

## Notation

Classical sequential growth (CSG, Rideout-Sorkin): couplings t_0 = 1, t_k >= 0, t_1 > 0 ("admissible input"); a newborn
with n predecessors chooses a subset S with probability proportional to t_|S|. Transitive percolation: t_k = r^k,
p = r/(1+r). Post: an element comparable with every other. After a post with n ancestors the new era is CSG with
renormalised couplings T_i(n) = sum_j C(n,j) t_{i+j} (n-th iterate of (R t)_i = t_i + t_{i+1}; MORS 2001). Raw ratio
r_i(n) = T_{i+1}(n)/T_i(n); compact ratio h_i(n) = T_{i+1}(n)/T_i(n+1) = r_i/(1+r_i) in [0,1]; spread w_m(n) =
max_{i<=m} h_i(n) - min_{i<=m} h_i(n). P_{n,H}: law of the first H births after a post with n ancestors; Q_{p,H}:
originary percolation OP(p) on H births; d_TV total variation. MORS conjecture (Conjecture 1.1): for every eps, m the
fraction of n < N at which r_1(n), ..., r_m(n) are within eps of each other (or all > 1/eps) tends to one.

## Claims and where they are proved

| ID | Claim | Location | Status / dependence |
|---|---|---|---|
| EXCH | Renormalised couplings are conditional probabilities of the first two bits of an exchangeable law on binary strings weighted by t_{i+K}; covariance = spatial difference; drift identity for log h_i | Lemma 2.1, Remark 2.2 | written proof; exact checks: `independent.py` (40,190 nondegenerate binary-prefix cases), `audit_checks.py` (48,204 drift checks) |
| COUNT | MORS conjecture with rate: sum_{n<N} w_m(n) = O_{t,m}(log N), hence at most O(log N) exceptional n < N for any fixed test | Theorem 3.1, eq. (5) | written proof (Brightwell-Georgiou Lemma 5.1 + exact telescoping identity) |
| SHARP | A strictly positive input attains the order: r_1(n) -> 19/7, r_2(n) -> 63/19, h_2 - h_1 -> 20/533 along n = 3*2^j - 3 | Theorem 6.1, eq. (8), Figure 1 | written proof; `reproduce.py` (analytic limits, crossings, figure data), `audit_checks.py` (shoulders) |
| WINDOW | sum_{n<N} d_TV(P_{n,H}, Q_{h_1(n),H}) <= 27 H^3 [1 + log(N+H)] for every admissible input, N >= 1, H >= 2; mean error -> 0 when H = o((N/log N)^{1/3}) | Theorem 4.6, eq. (6) (Lemmas 4.1-4.5, Proposition 4.3) | written proof; `window_check.py` checks Lemma 4.5 and the sum exactly on 11 inputs (N = 40, H = 8) and 54 large-n cases (47 with bound < 1): consistency, not proof |
| VAR | V_L <= 1 + 2 log(L+1) (variation of the first coordinate) | Lemma 4.4 | written proof; `window_check.py`, `check_cosmic.py` (10,509 Pascal / monotone-mean checks) |
| REAL | In any realisation, at most 27 H^3 [1 + log(N+H)]/eta posts with < N ancestors have history law > eta from percolation; fraction -> 0 if Pi(N)/log N -> infinity | Corollary 5.1 | written proof (Markov + injection) |
| POSTS | If t_{k+1} >= a t_k, a positive fraction (lower limit >= gamma(beta) = prod_j (1-(1-beta)^j)^2, beta = a/(1+a)) of any deterministic index sequence are posts a.s. | Proposition 5.2 | written proof; post density credit: Alon-Bollobas-Brightwell-Janson; `independent.py`, `audit_checks.py` finite post products |
| DIAMOND | In one strictly positive model (b = 8), the fraction of realised posts with n_j = 9*8^j - 3 ancestors followed by a four-element diamond interval -> theta = 0.154442318074... (15.44%) a.s.; every percolation law or mixture gives at most p^4(1-p) <= 256/3125 = 8.192% (p = 4/5) | Corollary 6.2, eq. (11), Figure 2 | written proof; `diamond.py` computed enclosure 0.1544423180749142 < theta < 0.1544423180749143 (width < 6.7e-20) |
| PI574 | Four-element test at the sharp example: pi(19/7, 63/19) = 574/4653 > 3/25 (percolation ceiling) | Section 6.2 | written proof (sum-of-squares identity); `reproduce.py`, `audit_checks.py` |
| CEIL | Diamond frequency can approach the universal ceiling 1/2 | Proposition 6.3 | written proof (constructed witnesses) |
| SPIKE | Spiked input: unlabelled five-element shape probability -> 1/3, percolation < 3/25, distance >= 16/75 | Remark 6.4 | written proof; `check_cosmic.py` exact lower bounds increasing to 0.2130 at K = 1024 |
| SECTOR | Complex couplings in a sector of half-angle < pi/2 (or with |T^t| >= kappa T^s): compact ratios within eta of real ones except O(log N) indices | Theorem 7.1 | written proof |
| ENERGY | Geometric moduli, nonzero normalisers, finite phase energy E(u): amplitudes extend to infinite histories, sum(1-|chi_n|^2) <= (q/p) E(u), absolute continuity w.r.t. percolation; phases may wind for ever; whole future of a late post -> originary percolation in variation | Theorem 7.2, Section 7.3 | written proof; `reproduce.py` originary amplitude 0.288537645184 + 0.023654625413 i (two precisions; truncation < 2.3e-37) |
| PERIOD2 | Without such control a period-two example keeps coordinates apart (T1 T3 - T2^2 = -48 i (-1)^n 4^n/(1+i)^2) | Section 7.1 | written proof |
| PRECL | For every d >= 2 a model with all t_k != 0 gives the unique-origin (originary) event amplitude zero, the only vanishing factor at birth d | Proposition 7.3 | written proof; confirms by construction an expectation of Surya-Zalel |
| LIFT | Complex transition amplitudes exact on 357 histories from 1,024 directed-edge configurations on five labelled elements | Provenance section | `independent.py` |
| COOL | Supplement S1: infinitely many posts of vanishing density, effective percolation parameter decreasing to zero; post count Pi(N) >= c N / [(log N)^{1+pi^2/3} log log N] | Supplement S1 | written proof |

## Evidence

- [code/independent.py](code/independent.py) -> [results/independent_results.json](results/independent_results.json): exchangeable identities, four-vertex shape probabilities, complex lift, finite post products.
- [code/audit_checks.py](code/audit_checks.py) -> [results/audit_checks.txt](results/audit_checks.txt): drift and TV checks, geometries 19/7, 63/19, 574/4653, shoulders, one-sided windows.
- [code/diamond.py](code/diamond.py) -> [results/diamond.txt](results/diamond.txt): diamond constants and the theta enclosure (Figure 2 with `--plot`).
- [code/reproduce.py](code/reproduce.py) -> [results/reproduce.json](results/reproduce.json): sharp example limits and crossings, figure data, originary amplitude at two precisions (Figure 1 with `--plot`; needs mpmath).
- [code/check_cosmic.py](code/check_cosmic.py) -> [results/check_cosmic.txt](results/check_cosmic.txt): Pascal/monotone-mean (10,509), population variance (3,645), marked sampling laws (96), 16/75 shape witness.
- [code/window_check.py](code/window_check.py) -> [results/window_check.txt](results/window_check.txt): Lemma 4.5 and Theorem 4.6 on test inputs; ALL CHECKS PASSED.
- [results/interpreter.txt](results/interpreter.txt): interpreter and package versions of the archived run. [code/requirements.txt](code/requirements.txt): pins.
- [tools/compare_outputs.py](tools/compare_outputs.py): comparison policy; [REPLAY_RECEIPT.md](REPLAY_RECEIPT.md), [ENVIRONMENT.txt](ENVIRONMENT.txt): release replay; [REVIEW_SUMMARY.md](REVIEW_SUMMARY.md): internal review; [PRIOR_ART.md](PRIOR_ART.md) and [RESEARCH_GATES.json](RESEARCH_GATES.json): positioning, sources and limitation records; [refs.bib](refs.bib): bibliography.

## Credit and limits

- Credit: Martin, O'Connor, Rideout and Sorkin (problem, renormalisation map, oscillating example); Brightwell and
  Georgiou Lemma 5.1 (the monotone-mean inequality; the exact telescoping identity is the new step); Alon, Bollobas,
  Brightwell and Janson (post density); Surya and Zalel (complex growth, extension criterion, the expectation that phase
  cancellation can preclude a unique origin, written there as q_1 != 0); Dowker, Johnston and Surya (non-extension of
  complex percolation).
- The effective percolation parameter h_1(n) need not converge: the results prove closeness to the percolation family,
  not convergence to one member. The window exponent 3 is sufficient, not known to be optimal. Sampling at realised
  posts with positive frequency needs a lower bound on coupling ratios. The 15.44% and 1/2 models are constructed
  witnesses.
- CSG is a precursor model whose continuum limits are not like Minkowski space; nothing here is an observational
  prediction. Rank-one quantum measures are not classical probabilities.
- Open: optimal window exponent; realised posts without a ratio bound; a necessary and sufficient phase condition for
  extension.
- Universal statements rest on the written proofs; programs check finite instances, algebra and indexing. No human
  referee, independent reproduction or proof-assistant formalisation. Literature search of limited scope.

## Replay and records

Commands in [README.md](README.md). CI: [.github/workflows/replay.yml](.github/workflows/replay.yml). Hashes:
[MANIFEST.sha256](MANIFEST.sha256). Licences: [LICENSE.md](LICENSE.md); citation: [CITATION.cff](CITATION.cff).
