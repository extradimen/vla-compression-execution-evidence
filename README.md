# Paired VLA precision-execution study: revised supplementary data and analysis code

This supplement accompanies the revised manuscript. It preserves the original 1,920 episode records, 96 batch summaries, frozen estimates and development diagnostics byte for byte. It adds portable revision checks, a data dictionary, clarified units and evidence boundaries. No model, GPU inference, simulator episode or new final evaluation was run to produce this revision.

## Quick start

Extract the complete ZIP first. From its top directory run:

```
python3 code/reproduce_summary.py
python3 code/recheck_revision.py --output-dir revision-check-output
python3 code/build_manuscript_figures.py
```

The primary script now verifies all five frozen contrasts, including the joint configuration contrast. The first two scripts use the Python standard library (Python 3.10+ recommended). Figure rendering additionally uses NumPy and Matplotlib; the local verification versions are recorded in `analysis-environment.json`. These are analysis dependencies, not a reconstruction of the original A100 simulation environment. The figure script renders already supplied estimates; it does not rerun a model or estimate new effects.

`reproduce_summary.py` also accepts `--data-dir /path/to/data`. If obtained as a single `.py.txt` attachment, save a copy with a `.py` extension and provide the accompanying episode CSV through `--data-dir`. It accepts either `episodes.csv` or `ERX_supplement_episodes.csv`. The `.txt` suffix is an attachment compatibility convention; code does not need to appear in the journal's combined review PDF to be downloadable.

Verify file integrity before use with `shasum -a 256 -c SHA256SUMS` (or `sha256sum -c SHA256SUMS` on Linux). Do not run rendering in the only retained evidence copy: it regenerates the figure outputs, changing PDF metadata even when the scientific content is unchanged.

## Evidence and files

- `data/episodes.csv`: 1,920 final episodes, four arms, including failures; pairing key `(task_id, state_id, seed)`.
- `data/batches.csv`: 96 final batches. Each batch contains 20 episodes and one model initialization; batch-level server times and allocator peaks cannot be interpreted as individual-episode observations.
- `data/frozen_analysis.json`: sealed final estimates and 10,000-draw, eight-task cluster bootstrap intervals (seed 20261017). `reproduce_summary.py` independently recalculates the primary means and intervals using the same convention.
- `data/revision-table4-corrected-contrasts.csv`: all five correctly labelled manuscript Table 4 contrasts; the joint P4/E4 - U/E1 row changes both factors.
- `data/table-1-final-arms.csv` and `table-2-paired-effects.csv`: original summary table inputs. These filenames are release identifiers, not the revised manuscript's table numbering.
- `data/table-3-development-diagnostics.csv`, `memory-lifecycle.json`, `module-attribution.json`, `offline-target-summary.json`, `offline-producer-result.json`: post-final development evidence. These are not independently frozen quality confirmation data.
- `data/holdout-reservation.json`: original reservation record. Its historical `status` text records the state at reservation, not the current completion state. Tasks 0-1 were reserved for development; final tasks are 2-9, initial-state IDs 20-39, seeds 53/67/79. Training exposure is unknown.
- `data/recheck_arms.csv`, `recheck_tasks.csv`, `recheck_summary.json`: appended revision calculations, including matched success discordance and leave-one-task-out sensitivity. Rerunning the portable code reproduces numerical fields; source-path keys differ from the private audit because this package uses portable filenames.
- `code/`: primary summary, portable revision recheck and figure builder.
- `figures/`: six manuscript figures and provenance. Numbering is: figure0 = manuscript Figure 1; figure3 = Figure 2; figure1 = Figure 3; figure4 = Figure 4; figure5 = Figure 5; figure2 = Figure 6.
- `DATA_DICTIONARY.md` and `SUPPLEMENTARY_NOTES.md`: interpretation, timing, memory and reproduction limits.
- `frozen-input-integrity.json`: SHA-256 equivalence to the original published data. `SHA256SUMS` covers this revision package.

## Interpretation limits

Task clusters, not policy calls or assumed independent training seeds, define the resampling unit. Eight retained tasks are fewer than the protocol's suggested ten. Fresh calculations of old outcomes are sensitivity checks, not new experimental replication.

Raw action traces, per-call monotonic timings, controller/node receipts, model weights and simulator assets are not part of this public package. Consequently, the frozen client-side latency quantiles, observation-age estimates and controlled GPU cost are supplied aggregate evidence; they cannot all be reconstructed from the episode CSV alone. Server mean call times and chunk-boundary L2 can be checked from released batch and episode summaries. The original raw evidence is retained in the project archive. The analysis scripts do not reconstruct the model, quantization kernels or simulation runtime and do not claim end-to-end experiment reproduction.

The offline development candidate uses W4 storage with W8 resident compute weights, dynamic A8, and a BF16 action head. Its 604,962,816 B weight-plus-scale field is distinct from the 725,068,704 B complete bundle. The target allocator peak reduction of 8.49% concerns one matched development condition. No physical memory peak, independent quality guarantee, robot safety, energy or monetary saving follows from it.

This anonymous supplementary copy contains no author-account repository URL. Repository information is provided separately to the editor. Third-party weights and simulator assets are obtained from their rights holders and are not redistributed here. No new third-party license grant is implied by this package.
