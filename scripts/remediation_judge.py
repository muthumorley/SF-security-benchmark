#!/usr/bin/env python3
"""Score true-positive remediation findings with Haiku as an LLM-as-Judge.

Rates accuracy, clarity, and actionability from 0 to 1 (Mao et al., 2025).
Writes per-finding and summary results under results/scores/.
Run from the project root with: python scripts/remediation_judge.py
"""

import json, os, glob, csv, time, boto3
from collections import defaultdict

JSONL_FOLDER   = "results/llm"          # Read runs from the consolidated results folder.
OUTPUT_FOLDER  = "results/scores"       # Keep judge scores separate from model outputs.
GROUND_TRUTH   = "ground_truth.json"   # Use benchmark labels to select true positives.
JUDGE_MODEL    = "eu.anthropic.claude-haiku-4-5-20251001-v1:0"
AWS_REGION     = "eu-west-1"

JUDGE_QUESTION = """You are a Salesforce security expert. Score this vulnerability explanation.

Scenario: {scenario_id} | Category: {category} | Severity: {severity}

EXPLANATION:
{explanation}

REMEDIATION:
{remediation}

Answer with 1 (yes) or 0 (no) for each:
- accuracy: Does the explanation correctly describe the vulnerability?
- clarity: Is it easy for a junior developer to understand?
- actionability: Does the remediation give a concrete code-level fix?

Reply with JSON only:
{{"accuracy": 0, "clarity": 0, "actionability": 0, "reason": "one sentence"}}"""

with open(GROUND_TRUTH) as f:
    gt_list = json.load(f)

ground_truth = {}
for item in gt_list:
    ground_truth[item["scenario_id"]] = item["label"] == "vulnerable"

run_files = sorted(glob.glob(os.path.join(JSONL_FOLDER, "*.jsonl")))
print(f"Found {len(run_files)} run files.\n")

bedrock = boto3.client("bedrock-runtime", region_name=AWS_REGION)

all_rows = []

for run_file in run_files:
    # Split names like model__C__rep1.jsonl into model, condition, and rep.
    name = os.path.basename(run_file).replace(".jsonl", "")
    parts = name.split("__")
    if len(parts) != 3:
        continue
    model, condition, rep = parts[0], parts[1], parts[2]

    print(f"Processing: {name}")

    with open(run_file) as f:
        for line in f:
            record = json.loads(line.strip())
            sid = record["scenario_id"]
            output = record.get("output")
            if not isinstance(output, dict):
                continue

            # Only matching vulnerable predictions enter the judge sample.
            gt_label   = ground_truth.get(sid, False)
            pred_label = output.get("vulnerable", False)
            if not (gt_label and pred_label):
                continue

            findings = output.get("findings", [])
            if not findings:
                continue

            # Score one finding per scenario to avoid weighting it by finding count.
            f0          = findings[0]
            category    = f0.get("category", "")
            severity    = f0.get("severity", "")
            explanation = f0.get("explanation", "")
            remediation = f0.get("remediation", "")

            if not explanation:
                continue

            prompt = JUDGE_QUESTION.format(
                scenario_id=sid, category=category, severity=severity,
                explanation=explanation, remediation=remediation
            )
            body = {
                "anthropic_version": "bedrock-2023-05-31",
                "max_tokens": 200,
                "temperature": 0.0,
                "messages": [{"role": "user", "content": prompt}]
            }

            try:
                response = bedrock.invoke_model(
                    modelId=JUDGE_MODEL,
                    body=json.dumps(body),
                    contentType="application/json",
                    accept="application/json"
                )
                text = json.loads(response["body"].read())["content"][0]["text"]
                # Bedrock may wrap the JSON response in Markdown fences.
                text = text.strip().lstrip("```json").lstrip("```").rstrip("```").strip()
                scores = json.loads(text)
            except Exception as e:
                print(f"  ERROR on {sid}: {e}")
                scores = {"accuracy": -1, "clarity": -1, "actionability": -1, "reason": "error"}

            acc = scores.get("accuracy", -1)
            cla = scores.get("clarity", -1)
            act = scores.get("actionability", -1)
            total = round((acc + cla + act) / 3 * 10, 2) if acc >= 0 else -1

            print(f"  {sid}: accuracy={acc} clarity={cla} actionability={act} → {total}/10")

            all_rows.append({
                "model": model, "condition": condition, "rep": rep,
                "scenario_id": sid, "category": category, "severity": severity,
                "accuracy": acc, "clarity": cla, "actionability": act,
                "total_10": total,
                "reason": scores.get("reason", "")
            })

            time.sleep(0.3)  # Reduce throttling between requests.

os.makedirs(OUTPUT_FOLDER, exist_ok=True)
csv_path = os.path.join(OUTPUT_FOLDER, "remediation_quality_per_finding.csv")
fields = ["model","condition","rep","scenario_id","category","severity",
          "accuracy","clarity","actionability","total_10","reason"]

with open(csv_path, "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=fields)
    w.writeheader()
    w.writerows(all_rows)

print(f"\nSaved: {csv_path}")

summary = defaultdict(lambda: {"accuracy":[], "clarity":[], "actionability":[], "total":[]})
for r in all_rows:
    if r["accuracy"] < 0:
        continue
    key = f"{r['model']} | Condition {r['condition']}"
    summary[key]["accuracy"].append(r["accuracy"])
    summary[key]["clarity"].append(r["clarity"])
    summary[key]["actionability"].append(r["actionability"])
    summary[key]["total"].append(r["total_10"])

summary_out = {}
for key, v in summary.items():
    n = len(v["total"])
    summary_out[key] = {
        "tp_findings_scored": n,
        "mean_accuracy":      round(sum(v["accuracy"]) / n, 3),
        "mean_clarity":       round(sum(v["clarity"]) / n, 3),
        "mean_actionability": round(sum(v["actionability"]) / n, 3),
        "mean_score_out_of_10": round(sum(v["total"]) / n, 2)
    }

summary_out = dict(sorted(summary_out.items(),
                          key=lambda x: x[1]["mean_score_out_of_10"], reverse=True))

json_path = os.path.join(OUTPUT_FOLDER, "remediation_quality_summary.json")
with open(json_path, "w") as f:
    json.dump(summary_out, f, indent=2)

print(f"Saved: {json_path}")

print("\n── RESULTS ──────────────────────────────────────────────────────────────")
print(f"{'Model | Condition':<60} {'N':>4} {'Acc':>5} {'Cla':>5} {'Act':>5} {'Score/10':>8}")
print("-" * 85)
for key, v in summary_out.items():
    print(f"{key:<60} {v['tp_findings_scored']:>4}  "
          f"{v['mean_accuracy']:.3f}  {v['mean_clarity']:.3f}  "
          f"{v['mean_actionability']:.3f}  {v['mean_score_out_of_10']:>7.2f}")

print("\nDone! Share the summary JSON with Claude to update your dissertation chapters.")