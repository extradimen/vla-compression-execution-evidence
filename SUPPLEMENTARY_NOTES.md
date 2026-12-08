# Supplementary notes: evidence boundaries and revision checks

## S1. Frozen final evaluation

The final 2 x 2 grid comprises 8 LIBERO-spatial tasks (IDs 2-9), 20 reserved initial states (IDs 20-39), three evaluation seeds (53, 67, 79), two precision routes and two execution lengths. There are 480 episodes per arm, 1,920 episodes in total, and 96 batches. Development tasks 0-1 were not added to the final set. The original ten-task recommendation was not met, and training exposure is unknown.

The primary script independently reproduces success and all-attempt episode-time means, paired task effects and their original task-cluster bootstrap convention (10,000 draws; seed 20261017). The revision recheck adds success-pair discordance and leave-one-task-out sensitivity. Both retain all failures. Numerical equivalence is checked against the supplied frozen analysis; this is reanalysis of existing evidence, not new inference or simulation.

## S2. Timing and action execution

The server inference clock encloses get_action and CUDA synchronization. The client call clock starts after observation conversion and includes request/response transport. Episode wall time begins before reset and ten stabilization steps. Accordingly, a client call mean need not equal a server call mean.

The synchronous client advances the simulator through explicit env.step calls, including stabilization and applied actions. It does not advance simulation during policy waiting. At E1 or E4 it applies up to one or four actions from the returned sequence before observing again. Wall-clock observation age and block-boundary action L2 characterize the tested controller; neither implies physical safety or latency-induced motion in a paused simulator.

## S3. Matched success checks

At E1 there are 33 U-fail/P4-success pairs and 24 U-success/P4-fail pairs. At E4 the corresponding counts are 19 and 20. These counts alone do not establish success improvement or non-inferiority. The original eight-task intervals remain the primary reported uncertainty; the appended leave-one-task-out results characterize sensitivity to individual retained tasks.

## S4. Post-final development and offline preparation

The profiler and offline candidate were evaluated after the final grid, at development task 0/state 20/seed 53, E1 with four denoising steps. Named attribution records 84 backbone modules invoked once and 32 action-head modules invoked 128 times in aggregate. Inclusive profiler scopes overlap and cannot be summed into an exclusive causal breakdown.

The offline candidate retains the action head in BF16 and seals the converted backbone for W8 resident compute from W4 storage with dynamic A8. The weight-plus-scale field is 604,962,816 B; the full sealed material is 725,068,704 B. The matched BF16 target allocator peak is 5,682,665,472 B; the offline target peak is 5,200,095,232 B. Thus the same-unit reduction is 482,570,240 / 5,682,665,472 = 8.491969875%. Comparing BF16's 5.683 GB with the target's 4.843 GiB mixes units.

The producer separately peaks at 9,603,243,008 allocator bytes. Historical controlled producer and target durations are approximately 31.370 and 65.781 GPU seconds, respectively; transfer and checksum acceptance are additional terms. Producer/target control receipts are retained privately rather than recomputed from the released summary JSON. Ninety steady target calls averaged 0.341750 s versus 0.305555 s in the matched BF16 development reference, about 11.85% slower. Amortizing one-off production does not reverse that steady-call latency ordering. The single observed successful episode is not independent quality confirmation.

## S5. Reproduction scope and changes from the original supplement

All original data files remain byte-identical. The revised package fixes standalone primary-script path handling, appends portable revision checks and documents exact units, task IDs and timing boundaries. Original table input filenames are stable release identifiers; a figure-to-manuscript mapping is in the README.

The package reproduces published summary calculations and figure construction. It does not contain all raw action/timestamp traces, controller receipts, model weights or simulator assets. The frozen observation-age distribution, client timing distribution and control-cost records cannot all be recreated from the episode CSV alone. Those limitations are explicit so that a successful analysis-script run is not confused with reproduction of the original A100 experiment.

## S6. Correction to the joint-configuration contrast label

The frozen `combined_vs_reference` contrast is P4/E4 minus U/E1. Its episode-time effect is -20.65 s (95% interval -23.47 to -18.11) and success difference is +5.00 percentage points (-1.88 to +13.96). It changes both precision and execution. A previous manuscript table incorrectly labelled this as E4 minus E1 within P4; the revised Table 4 corrects that label. The actual within-P4 episode-time difference of arm means is approximately -51.99 s, not -20.65 s. No confidence interval for the joint contrast is transferred to this within-P4 difference. The five original frozen contrasts and their intervals are unchanged.
