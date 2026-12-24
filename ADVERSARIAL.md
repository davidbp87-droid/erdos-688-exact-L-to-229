# Adversarial self-audit — Erdős #688 package

Depth note: this front ran as a subagent at depth 2/2, so no independent
reviewer subagent could be spawned; this is a self-audit. The parent agent
may commission an independent no-verdict review. The verifier is designed so
that a reviewer needs to trust only verify.py / verify_all.py (stdlib) and
the argument in README.md, not the search code or the LP solver.

## Statement fidelity
- Problem: ε_n maximal with classes for primes n^{ε_n} < p ≤ n covering
  [1, n]; is ε_n = o(1)? Source: erdosproblems.com #688 / Erdős Problem a
  Day #688 (OPEN, no prize), checked 2026-12-24.
- L(n) reformulation: P(n,q) = primes q ≤ p ≤ n. If P(n,q) covers and
  q' = next prime, P(n,q') ⊊ P(n,q) may or may not cover. L(n) = max
  covering q. ε_n as supremum equals log L(n)/log n: for ε < log L(n)/log n,
  n^ε < L(n), so primes in (n^ε, n] include P(n, L(n)) plus possibly more,
  hence cover; for ε > log L(n)/log n, n^ε > L(n), primes in (n^ε, n] are
  a subset of P(n, q') (q' next prime), which does not cover, and removing
  primes cannot create a covering. At ε exactly = log L(n)/log n the strict
  inequality p > n^ε excludes p = L(n); this is why ε_n is read as a
  supremum. The package claims L(n) values; ε_n = log 3/log n is stated
  under that supremum reading, matching the prior verified submission.
- Off-by-one checks: points are 1..n inclusive; primes p ≤ n inclusive;
  residue 0 class is {p, 2p, ...} ∩ [1,n]; a_p ∈ [0, p). Verifier enforces
  assignment keys = exactly the primes in [q, n] and 0 ≤ a_p < p, and tests
  every x ∈ [1, n].

## Certificate soundness
- LP leaf inequality (*) direction re-derived in README. Key step: each
  x ∈ U with W_x > 0 is in the chosen class of at least one remaining prime,
  so Σ_x W_x ≤ Σ_p (weight of U-points in p's chosen class) ≤ Σ_p max_a.
  Strict < in (*) contradicts covering. Weights must be nonnegative
  integers supported on U; verifier checks x ∈ U, w > 0 int, no duplicates.
- Branching completeness: non-root nodes must have children for *all*
  residues 0..p−1 of the branch prime (verifier asserts set equality);
  branch prime must be in remaining set; U and remaining set are recomputed
  by the verifier from the path, never read from the certificate.
- Root reflection: x ↦ n+1−x maps [1,n] to itself and class a mod p to
  class (n+1−a) mod p for every p simultaneously, so a covering with root
  residue a exists iff one with root residue (n+1−a) mod p exists. Verifier
  asserts root children are exactly {min(a, (n+1−a) mod p)}. Reflection is
  used only at the root (verifier asserts empty path). Failure mode if this
  were wrong: a missing residue class at the root. The brute-force
  cross-check (small n, q, including root reflection) would catch it.
- Cover leaf: verifier requires U empty and re-checks the full assignment
  (path residues, remaining primes set to 0) from the definition.
- Union leaf: verifier recomputes Σ max class size < |U|.
- Floating point: LP optimum sign is never trusted. A node is pruned only
  after integer weights satisfying (*) exactly are found (scale_certificate
  in lp_cover.py/.cpp); otherwise the search branches deeper. IPM without
  crossover returns interior weights; scaling D ∈ {10^6..10^10} with exact
  re-verification makes solver tolerance irrelevant to soundness. It could
  affect *completeness* (failure to prune ⇒ larger tree / timeout), never
  correctness of a shipped certificate.
- Solver bugs (HiGHS, matrix construction, prime list in search code):
  irrelevant to shipped claims because verify.py recomputes primes, U,
  remaining primes and (*) from scratch. Search-code prime list bugs could
  only make certificates fail verification.

## Witness soundness
- Assignments checked directly: every x ∈ [1,n] has some p with x%p = a_p.
- SA heuristic failures (best_uncovered ≥ 1) are reported as non-results;
  no non-existence claim rests on SA, SAT, or MILP pilots.
- L(251) = 5 needs both q=5 witness and q=7 NO certificate; both shipped.
  For other q=5 witness n, only L(n) ≥ 5 is claimed (q=7 not decided there,
  except where a q=7 certificate is shipped).

## Cross-checks / controls
- Brute force vs LP solver, 38 cases n ∈ [5,18], q ∈ {2,3,5}
  (product-bounded, including YES cases at q=2): test_brute.py, all pass
  (logs/test_brute.log).
- Known-table consistency: q=5 NO throughout [180,229] (beyond prior range,
  consistent with L=3 trend). Prior exact table itself is cited, not
  re-proved; new claims do not depend on it except for the statement
  "first L(n) ≥ 5 lies in (229, 251]", which uses vjsrpz for n ≤ 179
  plus shipped certificates for [180, 229]. If vjsrpz were wrong, the
  shipped range and L(251)=5 would still stand; only the "first" bracket
  would widen.
- Negative controls in verify_all.py: equal-weights mutation of an LP leaf
  (rejected: 133 !< 123 at n=180 leaf), dropped root branch (rejected),
  incomplete assignment (rejected). A single-weight small mutation can still
  pass when the margin is large — that is expected and not a verifier bug;
  the control uses mutations that break (*).
- Clean-copy test: package copied to a fresh directory, ./run.sh
  (verify_all.py) run from there: ALL CHECKS PASS (see logs/).

## Novelty / scope honesty
- Prior exact to 179 (vjsrpz, VERIFIED). Searches 2026-12-24 found no exact
  values beyond 179 and no q=5 covering witness. Dated-search caveat only.
- Discarded candidates en route (resolved in substance / record too far):
  #824, #830, #852, #839, #640, #650, #775, #785, #793 (see RESEARCH.md).
- No asymptotic progress: ε_n = o(1) untouched. No prize (none offered).
- Gap (229, 251) undecided except listed q=5 witnesses ≥ 251 and any
  shipped sporadic NO certificates; SA near-misses there are not evidence
  of non-existence and are labelled as such.

## Residual risks
- verify.py itself could have a bug shared with the claim (e.g. prime
  generation). Mitigation: sieve is 6 lines, brute-force test uses the same
  primes_upto — a reviewer should eyeball it; assignments include prime
  keys explicitly so a missing prime would show as key mismatch only if
  verifier's list is right. Independent reimplementation by reviewer is
  the real check.
- JSON certificate parsing: weights are JSON integers (≤ ~10^10 scale);
  Python int is exact. No float weights are shipped.
- Reflection representatives formula duplicated in solver and verifier;
  brute-force test is the guard.
