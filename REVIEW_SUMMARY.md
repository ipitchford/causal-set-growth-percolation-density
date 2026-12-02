# Review summary (internal, AI-assisted)

This release has had internal AI-assisted review only. It is not peer review, independent reproduction or formal
verification. The paper merges two drafts prepared in the same project: the base paper on the density conjecture and a
companion that contributed the coupling-uniform variation bound (Lemma 4.4), the spiked-input idea (Remark 6.4) and
`code/check_cosmic.py`. One release, one DOI.

## What was done (November-December 2026)

1. A five-role Claude review panel (editor, methodology, domain, perspective, devil's advocate), run as two Claude
   subagents, with exact recomputation of the load-bearing identities.
2. An AI-assisted adversarial review of the original manuscripts by Codex (model gpt-6-astra), asked for the strongest
   counterexample or gap, with no desired verdict.
3. A clean replay of every shipped script from a fresh copy, with negative controls.
4. One revision round, including two extensions (below), a full restructure for readability and the conversion of every
   `assert`-based check into explicit checks that also fail under `python -O`.
5. A re-review of the changes and a proof audit of new and rewritten proofs, including an independent exact attack on the
   new window theorem (12 adversarial and 400 random inputs, full-history total variation for H <= 5; no violation).
6. A Codex (gpt-6-astra) audit of the new and rewritten proofs; every item was actioned before freezing.

No reviewer, model or the lead editor found a correctness defect in the main results.

## Main objections and how they were resolved

| Objection | Resolution |
|---|---|
| The two drafts had two different window theorems (a coupling-dependent H^3 bound and an absolute H^4 bound) | Extension: one theorem with an absolute constant, sum_n d_TV <= 27 H^3 [1 + log(N+H)] for every admissible input (Theorem 4.6, Lemmas 4.4-4.5); Remark 4.7 records why the variation bound cannot replace the logarithmic budget |
| Results were stated for ancestor counts, not for posts that actually occur | Extension: Corollary 5.1 (any realisation, any input, few exceptional posts); Proposition 5.2 under a lower ratio bound |
| Is the window exponent 3 optimal? | Attempted within a bounded budget, not resolved; stated as open problem (1) |
| Readability and notation collisions | Restructured: plain introduction (problem, why it matters, what was known, what is new, idea of proof, roadmap, notation table); every section opens with a purpose sentence; colliding symbols renamed |
| The debt to Brightwell and Georgiou was understated | Abstract and Section 1.5 say the proof combines their Lemma 5.1 with an exact telescoping identity; Remark 2.2 states the equivalence |
| The original title suggested attraction to a fixed percolation law | New title; introduction and conclusions say no parameter is selected |
| Checks relied on `assert`; one script printed a fixed enclosure | Explicit checks with non-zero exit; `diamond.py` now prints the computed enclosure rounded outward; negative controls run |
| Missing or misattributed literature | Added Alon-Bollobas-Brightwell-Janson (post density, primary credit), Brightwell-Luczak, Dowker 2025 lectures, Dowker-Johnston-Surya, Dowker-Zalel 2017 and 2023, Brightwell et al. 2003, Sorkin 2000 |
| Surya-Zalel was described as posing a question | Now "confirms by construction an expectation"; the text notes their condition is printed as q_1 != 0 and that t_1 != 0 is the reading used here |
| A labelled-only spiked witness (1/27) was weak | Rewritten with an unlabelled five-element shape: probability -> 1/3, percolation < 3/25, distance >= 16/75 (Remark 6.4, checked by `check_cosmic.py`) |
| The window check at N = 40 was vacuous (bounds >= 1) | Added an exact large-n sweep (n = 256, 1024, 4096; 54 cases, 47 with bound < 1; all hold); the paper says the small sweep is a consistency check |
| Endpoint cases of Lemma 2.1; conditioning on a null post event; complex summaries omitted hypotheses | Identities stated for 0 < p < 1 with endpoints via reweighting; effective law defined by finite-horizon conditioning; geometric moduli, nonzero normalisers and d >= 2 stated wherever the complex results are summarised |

## Remaining limits

The effective percolation parameter need not converge; the window exponent is not known to be optimal; sampling at
realised posts needs a ratio bound; the 15.44% and 1/2 models are constructed witnesses; CSG is a precursor model and
nothing here is an observational prediction. Four cited works (Diaconis-Freedman 1980, Stam 1978, Steele 1986,
Ash-McDonald 2005) are cited only for what their publisher abstracts state; none is load-bearing beyond that, and the
paper proves its own sampling lemmas.
