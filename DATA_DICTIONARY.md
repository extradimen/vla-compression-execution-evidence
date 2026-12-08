# Data dictionary and measurement boundaries

## Final-grid episode records

`episodes.csv` contains one row per attempted episode, with no success-based filtering.

| Field | Meaning and unit |
| --- | --- |
| arm | U_E1, P4_E1, U_E4, P4_E4; U is BF16, P4 is the original packed route |
| task_id | Actual LIBERO-spatial suite ID, 2 through 9; not an ordinal 0-7 label |
| state_id | Reserved initial-state index, 20 through 39 |
| seed | Recorded evaluation seed: 53, 67 or 79; not an independent trained policy |
| success | Binary simulator success result, 0 or 1 |
| action_steps | Number of executed action steps recorded for the episode |
| restricted_steps_to_success | Success-step value with the frozen failure restriction; preserve original values and analysis definition |
| episode_wall_seconds | All-attempt client wall time, starting before reset and ten stabilization steps; includes waiting for policy replies |
| inference_calls | Policy request count in the episode |
| boundary_action_delta_l2_mean | Episode mean L2 action change at recorded chunk boundaries; not physical jerk or a safety metric |
| all_action_delta_l2_mean | Episode mean L2 action change over recorded adjacent actions |

## Final-grid batch records

`batches.csv` contains one row per (arm, task_id, seed), 20 episodes per batch.

| Field | Meaning and unit |
| --- | --- |
| episode_count, successes, inference_calls | Batch totals |
| model_load_wall_seconds | Server model-load time in seconds |
| quantization_prepare_wall_seconds | Server preparation time in seconds; separate from steady calls |
| inference_wall_seconds_total | Sum of server get_action plus CUDA-synchronization durations; excludes client transport |
| gpu_peak_allocated_bytes | PyTorch maximum allocated bytes during that batch process; not a physical VRAM peak |
| post_prepare_gpu_allocated_bytes | PyTorch allocated bytes after preparation |
| packed_weight_and_scale_storage_bytes | Historical implementation field; representation depends on route and must be read with its resident format |

The server mean is sum(inference_wall_seconds_total) / sum(inference_calls). The frozen final client-side latency also includes request/reply transport and begins after observation conversion. These clocks have different boundaries and should not be compared as contradictory estimates.

## JSON evidence and appended checks

`frozen_analysis.json` contains arm summaries, paired contrasts, task-level effects and bootstrap settings. Success differences are fractions (multiply by 100 for percentage points); wall differences are seconds. Contrast signs are P4 minus U, E4 minus E1, or the specified difference in differences. The `combined_vs_reference` key is P4/E4 minus U/E1, changing both factors; it is not E4 minus E1 within P4.

`recheck_arms.csv` recomputes episode means and server-call means and copies clearly labelled frozen aggregates. `recheck_tasks.csv` contains actual task IDs and E strata with 60 matched pairs per row. `recheck_summary.json` also records binary-pair discordance and leave-one-task-out effects. Its `discordant_00` legacy key denotes both routes failing, which is concordance; the two genuinely discordant cells are 01 and 10.

Development files have one-condition scopes. In `module-attribution.json`, `modules` counts modules, `profiled_calls` counts invocations, nominal byte saving compares designated weights and caches, and `module_cpu_total_scope_ms` is inclusive CPU scope. These fields are not additive causal delays.

## Memory units and offline workflow

1 GB = 1,000,000,000 B; 1 GiB = 1,073,741,824 B. Historical matched development values are:

| Quantity | Bytes | Interpretation |
| --- | ---: | --- |
| BF16 complete target allocator peak | 5,682,665,472 | 5.682665472 GB = 5.292394638 GiB |
| Offline complete target allocator peak | 5,200,095,232 | 5.200095232 GB = 4.842966080 GiB |
| Difference | 482,570,240 | 8.491969875% of BF16 peak |
| Offline resident weights plus scales | 604,962,816 | Historical weight/scale field, excluding other bundle content |
| Complete sealed bundle | 725,068,704 | 725.068704 MB; includes additional buffers and packaging |
| Independent producer allocator peak | 9,603,243,008 | Separate producer process; not included in target peak |

The offline route has W4 storage, W8-resident weights, dynamic A8 and BF16 action head. CPU RAM (`cpu_peak_rss_kib`) and sampled driver memory are distinct quantities. A single sampled driver value is not a physical peak. A development success of 1/1 cannot establish a success rate.
