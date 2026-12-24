# Logs
- batch_181_240.log — whole-tree LP-certificate runs (nice -n 10, 3 parallel
  workers, 600 s timeout per n): NO certificates for n=180..228 except
  n=229..232 which timed out whole-tree; batch stopped by the author at
  n=233..235 to free CPU for subtree runs. Times are wall times on a shared
  machine, not benchmarks.
- subtrees_229.log — n=229 decided by 21 depth-2 subtree runs
  (prefixes 5:a, 7:b) combined by combine_subtrees.py: 5,635 nodes,
  5,319 LP leaves, max depth 12, verified.
- test_brute.log — brute-force cross-check, 38 cases, all pass.
- SA heuristic searches for q=5 witnesses (not shipped in full): witnesses
  found at n=251,252,253,257,258,260,261,262,263,267,269,270,271,272;
  n=241..250 gave best_uncovered 1-2 in three 25 s seeds each (non-result,
  no non-existence claim). q=3 witnesses for n=180..272 found by SA seed 5
  in under a second each and verified point by point.
- Pilots that did not work (not used for claims): plain MILP feasibility
  (HiGHS, no verdict at 120 s for n>=179), max-covered MILP (far from SA),
  plain SAT / naive cube-and-conquer (Kissat timeouts at n=179..200),
  naive subgradient for the dual LP (failed to find negative values).
