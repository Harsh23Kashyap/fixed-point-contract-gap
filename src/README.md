# src

The study library, reimplemented from the paper's equations (nothing copied from the unlicensed case-study notebook).

- fxp_contracts.py: the per-operation fixed-point contracts of case study 5.4 as Pacti polyhedral contracts, their truncation and lattice constants, and bound read-out from a composed contract.
- fxp_sim.py: exact bit-level simulation of the 3-tap filter in integer arithmetic, the exhaustive maximum E and the per-operation maxima behind B_T.
- study.py: per-configuration measurements, the development slice and sealed evaluation cohort rules, and the analysis (decomposition, median, cluster bootstrap, sign test, verdict).

These files are sealed in results/freeze.json; a change needs an AMENDMENT file and a new run. They are used through scripts/ and tests/, with the environment in environment/.
