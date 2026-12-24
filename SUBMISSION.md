Subject: Erdős #688 — exact L(n)=3 extended to n=229; L(251)=5 (finite partial)

Dear Erdős Problem a Day team,

I submit a finite partial result on Erdős Problem #688 (estimate ε_n;
is ε_n = o(1)? — open, no prize). This does not solve the problem and makes
no asymptotic claim.

With L(n) = max{prime q ≤ n : one residue class modulo each prime
q ≤ p ≤ n covers [1, n]} (so ε_n = log L(n)/log n as a supremum), prior
exact values (submission vjsrpz, VERIFIED) gave L(n) = 3 for 67 ≤ n ≤ 179
and no L(n) ≥ 5 for n ≤ 179.

New results, all with exact certificates in the repository below:

1. L(n) = 3 for every n in [180, 229].
2. L(251) = 5, via an explicit covering with primes ≥ 5 and a proof that
   primes ≥ 7 do not cover [1, 251]. Hence the first n with L(n) ≥ 5 lies
   in [230, 251].
3. Explicit coverings with primes ≥ 5 at n = 252, 253, 257, 258, 260, 261,
   262, 263, 267, 269, 270, 271, 272.

Method: branch-and-bound over the smallest primes with LP-dual pruning.
Each pruned leaf carries nonnegative integer weights W_x on the uncovered
set U satisfying Σ_p max_a Σ_{x∈U, x≡a (mod p)} W_x < Σ_x W_x, which
certifies non-covering by a counting argument. Weights are found with
HiGHS (fractional-cover dual LP) but verified in exact integer arithmetic;
a stdlib-only verifier (verify_all.py) replays every certificate tree and
witness from the definitions, with negative controls. Covering witnesses
were found by simulated annealing and checked directly.

Repository: https://github.com/davidbp87-droid/erdos-688-exact-L-to-229 (commit 4f38b3e)
Verify: clone, then `python3 verify_all.py` (no LP solver needed).

Novelty caveat: searches on 2026-12-24 found no exact values beyond 179 and
no covering with primes ≥ 5; I claim only "to our knowledge not previously
recorded". n = 230..250 remain undecided here.

AI disclosure: this work was produced with substantial AI assistance
(Muse, an AI agent) under my direction — literature search, algorithm
design, code, computation, verification and drafting are AI-generated.
The claims are exactly those checkable by the shipped verifier.

David Balsa <davidbp87@gmail.com>
