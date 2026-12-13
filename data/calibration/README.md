# Saved calibration inputs for F1 and F2

[Download the archive](calibration_F1_F2_saved_data.zip) (approximately 1.1 MB).
These are the original saved calibration runs from 2 December 2026.

The archive contains both `validation/moments.csv` and
`baseline_validation/moments.csv`, their `runs.csv` tables, and all **60 NPZ journals**
referenced by the two moments tables. Paths inside the ZIP are relative to the
repository root and match the `series` column exactly.

- `validation`: 30 calibrated runs, `mm_softlimit=100`, `mm_min_quote=1`.
- `baseline_validation`: 30 baseline runs, `mm_softlimit=100`, `mm_min_quote=5`.
- Both: no dealers, `J_ref=0`, debug replications 30–59, 1500 prices, burn-in 500,
  and 999 log returns per run. Fixed parameters: `a1=0.6`, `a2=30`, `v1=0.1`.

Other calibration stages include their saved summary tables, as required by the
complete report generator; only the two validation stages include full NPZ journals.
The original market snapshot, locked protocol, decisions, reference figures, and
numerical figure tables are included too.

## Restore in a clean clone

With `requirements.txt` installed in `.venv`, run from the repository root:

```bash
shasum -a 256 -c data/calibration/calibration_F1_F2_saved_data.zip.sha256
unzip -o data/calibration/calibration_F1_F2_saved_data.zip -d .
.venv/bin/python -m calibration.report
```

Use a fresh checkout because extraction overwrites matching files. the ZIP supplies the original calibration inputs
and reference outputs at their original paths. No simulations or network access
are needed after restoration. The archive is tracked as a regular Git file;
its extracted stage directories remain excluded by `.gitignore`.

## Verification

All 60 runs' moment columns were recomputed from their original NPZ prices and
matched the saved tables. Restoring this ZIP into a clean tracked checkout and
running `calibration.report` reproduced F1, F2, `docs/calibration_acf.csv`, and
`docs/calibration_moments.csv` byte-for-byte in the recorded environment.

After extraction, `calibration_F1_F2_manifest.json` lists each data file's SHA-256;
`calibration_F1_F2_verification.json` records the check and package versions.
Plot files can differ in bytes with different plotting libraries or fonts;
the numerical comparison is the portable check. `README_F1_F2_DATA.txt` includes
fallback commands for replaying the locked calibration if the archive is unavailable.
