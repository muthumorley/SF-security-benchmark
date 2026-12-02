# SF Security Benchmark

MSc Research Project: *AI-Augmented Salesforce Security Hardening: LLM-Guided Misconfiguration Detection and Remediation in Salesforce CI/CD Pipelines* (NCI MSc Cloud Computing, 2026).

**Full benchmark: 30 scenarios — 5 categories × 6 scenarios (3 vulnerable + 3 secure).**

## Structure

```
scenarios/<ID>/force-app/main/default/   Apex + metadata (what the tools see)
ground_truth.json                        all 30 answer keys (the definitive answer key)
archive/ground_truth.pilot-10-scenarios.json   original 10-scenario pilot answer key (archived)
prompts/                                 fixed prompt templates (system, guidance, structured checks)
scripts/run_code_analyzer.sh             baseline: Salesforce Code Analyzer v5.16, all Security rules
scripts/bedrock_runner.py                LLM runs on Amazon Bedrock (eu.* prefix), conditions C–E
scripts/score2.py                        compares any tool's JSONL output with the answer key
results/code_analyzer/                   raw Code Analyzer output per scenario
results/llm/                             full 30-scenario LLM result files (dissertation dataset)
results/llm/archive/                     partial (10-scenario) and empty result files (pilot/failed)
results/scores/                          per-scenario CSV + summary JSON
```

Scenario IDs: `C<category>-V<n>` = vulnerable, `C<category>-S<n>` = secure.

## Categories and CWE mapping

| Category | Vulnerability class | CWE |
|---|---|---|
| C1 | SOQL Injection | CWE-89 |
| C2 | CRUD / FLS bypass | CWE-862 |
| C3 | Sharing misconfiguration | CWE-284 |
| C4 | Excessive permissions | CWE-250 |
| C5 | Guest user exposure | CWE-306 |

## Full 30-scenario ground truth

| ID | Category | Label | Severity |
|---|---|---|---|
| C1-V01 | SOQL injection | vulnerable | Medium |
| C1-V02 | SOQL injection | vulnerable | Medium |
| C1-V03 | SOQL injection | vulnerable | Medium |
| C1-S01 | SOQL injection | secure | – |
| C1-S02 | SOQL injection | secure | – |
| C1-S03 | SOQL injection | secure | – |
| C2-V01 | CRUD/FLS | vulnerable | Medium |
| C2-V02 | CRUD/FLS | vulnerable | Medium |
| C2-V03 | CRUD/FLS | vulnerable | Medium |
| C2-S01 | CRUD/FLS | secure | – |
| C2-S02 | CRUD/FLS | secure | – |
| C2-S03 | CRUD/FLS | secure | – |
| C3-V01 | Sharing | vulnerable | High |
| C3-V02 | Sharing | vulnerable | High |
| C3-V03 | Sharing | vulnerable | High |
| C3-S01 | Sharing | secure | – |
| C3-S02 | Sharing | secure | – |
| C3-S03 | Sharing | secure | – |
| C4-V01 | Excessive permissions | vulnerable | High |
| C4-V02 | Excessive permissions | vulnerable | High |
| C4-V03 | Excessive permissions | vulnerable | High |
| C4-S01 | Excessive permissions | secure | – |
| C4-S02 | Excessive permissions | secure | – |
| C4-S03 | Excessive permissions | secure | – |
| C5-V01 | Guest user | vulnerable | High |
| C5-V02 | Guest user | vulnerable | High |
| C5-V03 | Guest user | vulnerable | Medium |
| C5-S01 | Guest user | secure | – |
| C5-S02 | Guest user | secure | – |
| C5-S03 | Guest user | secure | – |

> **Label revision note:** C1-V01 severity was revised from High → Medium after the pilot phase. All dissertation experiment results were scored against the current `ground_truth.json` (Medium).

## Dissertation dataset — full 30-scenario result files

These 24 files in `results/llm/` are the dissertation's main dataset:

**Amazon Bedrock (eu.* prefix, eu-west-1):**
- `eu.amazon.nova-2-lite-v1_0__C__rep1/rep2.jsonl`
- `eu.amazon.nova-2-lite-v1_0__D__rep1.jsonl`
- `eu.amazon.nova-2-lite-v1_0__E__rep1.jsonl`
- `eu.anthropic.claude-haiku-4-5-20251001-v1_0__C__rep1/rep2.jsonl`
- `eu.anthropic.claude-haiku-4-5-20251001-v1_0__D__rep1.jsonl`
- `eu.anthropic.claude-haiku-4-5-20251001-v1_0__E__rep1.jsonl`
- `eu.anthropic.claude-sonnet-4-6__C__rep1/rep2.jsonl`
- `eu.anthropic.claude-sonnet-4-6__D__rep1.jsonl`
- `eu.anthropic.claude-sonnet-4-6__E__rep1.jsonl`

**Local Ollama:**
- `ollama_devstral_24b__C__rep1/rep2.jsonl`
- `ollama_devstral_24b__D__rep1.jsonl`
- `ollama_devstral_24b__E__rep1.jsonl`
- `ollama_gpt-oss_20b__C__rep1/rep2.jsonl`
- `ollama_gpt-oss_20b__D__rep1.jsonl`
- `ollama_gpt-oss_20b__E__rep1.jsonl`
- `ollama_qwen3-coder_30b__C__rep1/rep2.jsonl`
- `ollama_qwen3-coder_30b__D__rep1.jsonl`
- `ollama_qwen3-coder_30b__E__rep1.jsonl`

Partial runs and failed endpoint attempts are archived in `results/llm/archive/`.

## Run it

**1. Score a result file:**
```bash
python3 scripts/score2.py results/llm/eu.anthropic.claude-sonnet-4-6__C__rep1.jsonl
```

**2. Code Analyzer baseline** (needs Salesforce CLI + Java 11+):
```bash
npm install -g @salesforce/cli
sf plugins install code-analyzer
scripts/run_code_analyzer.sh
```

**3. LLM runs on Bedrock** (AWS credentials from Learner Lab; model access enabled):
```bash
pip install -r requirements.txt
# Dry run first (checks prompts, no cost):
python3 scripts/bedrock_runner.py --model-id <MODEL_ID> --condition C --dry-run
# Full run:
python3 scripts/bedrock_runner.py --model-id <MODEL_ID> --condition C --rep 1 --region eu-west-1
python3 scripts/score2.py results/llm/<MODEL_ID>__C__rep1.jsonl
```

Conditions: C = system + security guidance · D = C + structured checks · E = D + Code Analyzer findings.

## Prompt conditions

| Condition | Contents |
|---|---|
| C | system.txt + guidance.txt |
| D | C + structured_checks.txt |
| E | D + Code Analyzer findings per scenario |

## Pilot (10 scenarios)

The original pilot ran 5 categories × 2 scenarios (1 vulnerable + 1 secure). Pilot result files and the original answer key are archived in:
- `results/llm/archive/` — partial 10-scenario result files
- `archive/ground_truth.pilot-10-scenarios.json` — original pilot answer key

**Pilot Code Analyzer baseline (v5.16.0, 10 scenarios):**
TP 4 · FP 0 · FN 1 · TN 5 → precision 1.00, recall 0.80, F1 0.89; category accuracy 0.75.

Pilot results are not used in the dissertation analysis.
