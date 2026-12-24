# Erdős Problem #688 — exact values of L(n) beyond n = 179, and first L(n) ≥ 5

**Finite partial result only. Erdős #688 remains open; no complete solution
and no prize is claimed.**

## The problem

Define ε_n maximal such that there is a choice of residue class a_p for every
prime n^{ε_n} < p ≤ n such that every integer in [1, n] satisfies at least one
congruence x ≡ a_p (mod p). Estimate ε_n; in particular, is ε_n = o(1)?
(Erdős proved ε_n ≫ log log log n / log log n; the question ε_n = o(1) is open.)

For a prime q ≤ n write P(n, q) = {p prime : q ≤ p ≤ n} and say P(n, q)
*covers* if one residue class modulo each p ∈ P(n, q) covers all of [1, n].
Define

    L(n) = max{ q ≤ n : q prime and P(n, q) covers }.

Reading ε_n as a supremum, ε_n = log L(n) / log n. Covering is monotone in q:
if P(n, q) covers then P(n, q₀) covers for every prime q₀ < q (extra classes
cannot uncover points). Hence L(n) = q follows from an explicit covering with
primes ≥ q together with a proof that primes ≥ (next prime after q) do not cover.

## Prior record (as of 24 December 2026)

Exact values were known for 11 ≤ n ≤ 179 (Erdős Problem a Day submission
vjsrpz, Fernando Moreno Ruiz, VERIFIED): L(n) = 2 for
n ∈ [11,42] ∪ [45,46] ∪ [50,60] ∪ {66} and L(n) = 3 for
n ∈ [43,44] ∪ [47,49] ∪ [61,65] ∪ [67,179]. In particular L(n) ≥ 5 never
occurs for n ≤ 179. Searches on 2026-12-24 found no exact values beyond 179
and no explicit covering with primes ≥ 5; this is a dated-search caveat, not
a priority proof.

## Result of this package


- **L(n) = 3 for every n in [180, 229]** (extending the exact range
  67 ≤ n ≤ 179), i.e. ε_n = log 3 / log n there.
- **L(251) = 5**: an explicit covering of [1, 251] by one class modulo each
  prime 5 ≤ p ≤ 251, and a proof that primes ≥ 7 do not cover [1, 251].
  Hence the first n with L(n) ≥ 5 is at most 251 (and, combined with the
  range above, lies in [230, 251]).
- Explicit coverings with primes ≥ 5 are also given at
  n = 252, 253, 257, 258, 260, 261, 262, 263, 267, 269, 270, 271, 272
  (witnesses.json), so L(n) ≥ 5 at those n. No claim is made for n in the
  remaining gap, where heuristic search found near-misses with one or two
  uncovered points but no covering, and no exact decision is claimed.

## Method: LP-dual certificates

The non-covering proofs are branch-and-bound trees whose leaves carry exact
integer certificates. At a node with uncovered set U ⊆ [1, n] and remaining
primes R, suppose nonnegative integer weights W_x (x ∈ U) satisfy

    Σ_{p ∈ R} max_a Σ_{x ∈ U, x ≡ a (mod p)} W_x  <  Σ_{x ∈ U} W_x.     (*)

Then no choice of classes for R covers U: if it did, each x ∈ U would
contribute W_x to the left-hand sum at least once (via a prime whose chosen
class contains x), contradicting (*). The union bound is the case W ≡ 1.

Weights are found by solving the fractional-cover dual LP

    minimise Σ_p t_p − Σ_x w_x  s.t. Σ_x w_x = 1, w ≥ 0,
             t_p ≥ Σ_{x ∈ U, x ≡ a (mod p)} w_x for all p ∈ R, residues a,

with HiGHS (IPM, no crossover). If the optimum is negative, the weights are
scaled to integers and (*) is verified in exact integer arithmetic before
the node is pruned; floating point is used only to *find* certificates,
never as part of the proof. Branching fixes the smallest remaining prime,
with reflection symmetry x ↦ n+1−x at the root only.

Covering witnesses (q = 3 for the exact range, q = 5 at the listed n) were
found by simulated annealing (sa688.cpp) and are checked directly from the
definition. The heuristic is not used for any non-existence claim.

## Verification (no LP solver trusted)

    python3 verify_all.py

stdlib-only: re-derives primes, replays every certificate tree in certs/
(checking that branching partitions all residues, resp. reflection
representatives at the root, and that (*) holds exactly at every LP leaf),
checks every witness assignment point by point, and runs negative controls
(mutated weights, dropped branch, incomplete assignment must be rejected).

Cross-checks performed before packaging (see ADVERSARIAL.md and logs/):
brute-force enumeration vs the LP solver for small n, q; reproduction of
known decisions (q = 5 impossible at n = 180, 190, 220, consistent with the
prior table's range); mutation/negative controls.

Regeneration (optional; certificates are shipped):
`lp_cover.py n q out.json` (needs numpy + highspy, or scipy) or
`lp_cover.cpp` built against HiGHS; `sa688.cpp` for witnesses.
All heavy runs were made with `nice -n 10` on a shared machine; wall times
in the certificates are therefore not benchmarks.

## Limitations

- Finite computation only: nothing here bears directly on whether
  ε_n = o(1), and no asymptotic claim is made.
- The values n = 230..250 are not decided here (exact decisions there
  exceeded the compute budget: n=229 alone needed a 5,635-node certificate
  tree; n=230, 231, 232 timed out at 600 s in whole-tree search).
- Novelty is based on searches dated 2026-12-24 (Erdős Problem a Day,
  erdosproblems.com, web search); unpublished or unindexed work may exist.
- Exactness for n ≤ 179 is cited from submission vjsrpz, not re-proved here;
  the new range [180, 229] and L(251) = 5 rest only on the shipped
  certificates and witnesses.

## Authorship / AI disclosure

Prepared by David Balsa <davidbp87@gmail.com> with substantial AI assistance
(Muse, an AI agent): literature search, algorithm design, code, computation,
verification and drafting were AI-generated under the author's direction.
The mathematical claims are exactly those checkable by verify_all.py.
