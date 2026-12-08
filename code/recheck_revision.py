"""Read-only recheck of the sealed ERX final grid and single-condition memory.

No simulator, model, network, or GPU is used. Results are written only to
--output-dir; supplied evidence files are never changed.
"""
from __future__ import annotations

import csv
import hashlib
import json
import math
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean

import argparse
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--data-dir', type=Path, default=Path(__file__).resolve().parents[1] / 'data')
parser.add_argument('--output-dir', type=Path, default=Path.cwd() / 'revision-check-output')
args = parser.parse_args()
SOURCE = args.data_dir.resolve()
OUT = args.output_dir.resolve()
OUT.mkdir(parents=True, exist_ok=True)

def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()

def read_csv(path: Path) -> list[dict]:
    with path.open(newline='') as handle:
        return list(csv.DictReader(handle))

episodes_path = SOURCE / 'episodes.csv'
batches_path = SOURCE / 'batches.csv'
analysis_path = SOURCE / 'frozen_analysis.json'
memory_path = SOURCE / 'memory-lifecycle.json'
target_path = SOURCE / 'offline-target-summary.json'
producer_path = SOURCE / 'offline-producer-result.json'
holdout_path = SOURCE / 'holdout-reservation.json'


episodes = read_csv(episodes_path)
batches = read_csv(batches_path)
frozen = json.loads(analysis_path.read_text())
memory = json.loads(memory_path.read_text())
target = json.loads(target_path.read_text())
producer = json.loads(producer_path.read_text())
holdout = json.loads(holdout_path.read_text())
arms = ["U_E1", "P4_E1", "U_E4", "P4_E4"]
assert len(episodes) == 1920 and len(batches) == 96
assert sorted({int(x["task_id"]) for x in episodes}) == holdout["independent_final_task_ids"]
assert all(Counter(x["arm"] for x in episodes)[a] == 480 for a in arms)

matched = defaultdict(dict)
for row in episodes:
    key = (int(row["task_id"]), int(row["state_id"]), int(row["seed"]))
    assert row["arm"] not in matched[key]
    matched[key][row["arm"]] = row
assert len(matched) == 480 and all(set(v) == set(arms) for v in matched.values())

def val(row: dict, field: str) -> float:
    return float(row[field])

arm_rows = []
for arm in arms:
    rows = [x for x in episodes if x["arm"] == arm]
    bat = [x for x in batches if x["arm"] == arm]
    f = frozen["arms"][arm]
    item = {
        "arm": arm,
        "episodes": len(rows),
        "successes": sum(int(x["success"]) for x in rows),
        "success_rate": mean(val(x, "success") for x in rows),
        "mean_all_attempt_episode_wall_s": mean(val(x, "episode_wall_seconds") for x in rows),
        "mean_inference_calls_per_episode": mean(val(x, "inference_calls") for x in rows),
        "total_inference_calls": sum(int(x["inference_calls"]) for x in rows),
        "mean_boundary_action_l2_per_episode": mean(val(x, "boundary_action_delta_l2_mean") for x in rows),
        "mean_policy_inference_s_per_call": sum(val(x, "inference_wall_seconds_total") for x in bat) / sum(int(x["inference_calls"]) for x in bat),
        "max_batch_allocator_bytes": max(int(x["gpu_peak_allocated_bytes"]) for x in bat),
        "frozen_gpu_seconds_per_success": f["controller_final_gpu_seconds_per_success"],
        "frozen_observation_age_s": f["observation_age_at_commit_seconds"]["mean"],
    }
    assert item["successes"] == f["successes"]
    assert math.isclose(item["mean_all_attempt_episode_wall_s"], f["episode_wall_seconds_all_attempts"]["mean"], abs_tol=1e-8)
    arm_rows.append(item)

with (OUT / "recheck_arms.csv").open("w", newline="") as handle:
    writer = csv.DictWriter(handle, fieldnames=arm_rows[0]); writer.writeheader(); writer.writerows(arm_rows)

task_rows = []
for task in holdout["independent_final_task_ids"]:
    for e in (1, 4):
        u, p = "U_E"+str(e), "P4_E"+str(e)
        cells = [v for key,v in matched.items() if key[0] == task]
        task_rows.append({"task_id": task, "E": e, "pairs": len(cells),
            "U_successes": sum(int(v[u]["success"]) for v in cells),
            "P4_successes": sum(int(v[p]["success"]) for v in cells),
            "paired_success_diff_pp": 100*mean(int(v[p]["success"]) - int(v[u]["success"]) for v in cells),
            "paired_all_attempt_wall_diff_s": mean(val(v[p],"episode_wall_seconds")-val(v[u],"episode_wall_seconds") for v in cells)})
with (OUT / "recheck_tasks.csv").open("w", newline="") as handle:
    writer = csv.DictWriter(handle, fieldnames=task_rows[0]); writer.writeheader(); writer.writerows(task_rows)

pairing = {}
for e in (1, 4):
    u,p="U_E"+str(e),"P4_E"+str(e)
    discordant = Counter((int(v[u]["success"]),int(v[p]["success"])) for v in matched.values())
    leave_one_out = []
    for task in holdout["independent_final_task_ids"]:
        cells = [v for key,v in matched.items() if key[0] != task]
        leave_one_out.append({"omitted_task_id":task,
            "success_diff_pp":100*mean(int(v[p]["success"])-int(v[u]["success"]) for v in cells),
            "wall_diff_s":mean(val(v[p],"episode_wall_seconds")-val(v[u],"episode_wall_seconds") for v in cells)})
    pairing[str(e)] = {"discordant_00":discordant[(0,0)],"discordant_01_U_fail_P4_success":discordant[(0,1)],
        "discordant_10_U_success_P4_fail":discordant[(1,0)],"concordant_11":discordant[(1,1)],
        "leave_one_task_out":leave_one_out,
        "frozen_task_cluster_bootstrap":frozen["paired_contrasts"]["compression_at_E"+str(e)]}

bf_bytes=round(memory["rows"][0]["lifecycle_peak_gib"]*2**30); target_bytes=int(target["gpu_peak_allocated_bytes"])
assert math.isclose(bf_bytes/2**30, memory["rows"][0]["lifecycle_peak_gib"], abs_tol=1e-8)
memory_checks={"bf16_bytes":bf_bytes,"bf16_GB":bf_bytes/1e9,"bf16_GiB":bf_bytes/2**30,
 "offline_target_bytes":target_bytes,"offline_target_GB":target_bytes/1e9,"offline_target_GiB":target_bytes/2**30,
 "difference_bytes":bf_bytes-target_bytes,"difference_GiB":(bf_bytes-target_bytes)/2**30,
 "relative_target_peak_reduction_percent":100*(bf_bytes-target_bytes)/bf_bytes,
 "producer_peak_bytes":producer["gpu_peak_allocated_bytes"],"producer_peak_GiB":producer["gpu_peak_allocated_bytes"]/2**30,
 "producer_artifact_bytes":producer["total_artifact_bytes"],"producer_artifact_MB":producer["total_artifact_bytes"]/1e6,
 "producer_artifact_MiB":producer["total_artifact_bytes"]/2**20,
 "offline_target_steady_s_per_call":target["inference_wall_seconds_excluding_warmup_and_profiler"]/target["steady_inference_calls"]}

out={"scope":"Read-only recomputation from sealed release CSV and existing development JSON; no new inference",
 "sources_sha256":{x.name:digest(x) for x in (episodes_path,batches_path,analysis_path,memory_path,target_path,producer_path,holdout_path)},
 "final_grid":{"episodes":len(episodes),"batches":len(batches),"paired_conditions":len(matched),"task_ids":holdout["independent_final_task_ids"],
   "development_task_ids":holdout["development_task_ids"],"arms":arm_rows,"pairing":pairing},
 "memory_one_development_condition":memory_checks}
(OUT / "recheck_summary.json").write_text(json.dumps(out,indent=2)+"\n")
print(json.dumps({"arms":arm_rows,"memory":memory_checks,"discordants":{k:{j:v for j,v in x.items() if j!='leave_one_task_out' and j!='frozen_task_cluster_bootstrap'} for k,x in pairing.items()}},indent=2))
