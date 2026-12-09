# SF Security Benchmark


**AI-Augmented Salesforce Security Hardening: LLM-Guided Misconfiguration Detection and Remediation in Salesforce CI/CD Pipelines**
MSc Research Project, NCI MSc Cloud Computing, 2026.

A 30-scenario Apex benchmark used to test how well six LLMs find Salesforce security problems, with and without Salesforce Code Analyzer findings in the prompt.

| | |
|---|---|
| Scenarios | 30 (5 categories x 3 vulnerable + 3 secure) |
| Models | 3 local (Ollama) + 3 cloud (Bedrock) |
| Conditions | C, D, E |
| Baseline | Salesforce Code Analyzer v5.16.0 |

---

## How it works

```mermaid
flowchart LR
    A[30 Apex scenarios<br/>scenarios/] --> B[Code Analyzer<br/>baseline scan]
    A --> C[Prompt builder<br/>condition C / D / E]
    B -->|findings, condition E only| C
    C --> D1[Bedrock<br/>Haiku, Sonnet, Nova]
    C --> D2[Ollama<br/>Devstral, GPT-OSS, Qwen3]
    D1 --> E[JSONL results<br/>results/llm/]
    D2 --> E
    G[(ground_truth.json)] --> F
    E --> F[score2.py<br/>precision, recall, F1]
    F --> H[results/scores/]
```

The model never sees `ground_truth.json`. It is only used by the scorer.

### Prompt conditions

| Condition | What the model gets |
|---|---|
| **C** | Apex + metadata + security guidance |
| **D** | C + six structured checks |
| **E** | D + Code Analyzer findings for that scenario |

---

## Project diagrams

### System architecture

![System architecture of the Salesforce security benchmark](system_architecture.png)

### Experiment pipeline

![Experiment pipeline for benchmark runs and evaluation](experiment_pipeline.png)

---

## Repository layout

```
scenarios/<ID>/force-app/main/default/   Apex + metadata for each scenario
ground_truth.json                        answer key for all 30 scenarios
prompts/                                 system, guidance, structured checks
scripts/run_code_analyzer.sh             Code Analyzer baseline
scripts/bedrock_runner.py                runs scenarios on Amazon Bedrock
scripts/score2.py                        scores any JSONL result file
results/code_analyzer/                   raw Code Analyzer output
results/llm/                             LLM results (24 main runs + 6 reruns)
results/scores/                          per-scenario CSV + summary JSON
```

Scenario IDs: `C<category>-V<n>` = vulnerable, `C<category>-S<n>` = secure.

---

## Quick start

**1. Score an existing result file** (no setup beyond Python)

```bash
python3 scripts/score2.py results/llm/eu.anthropic.claude-sonnet-4-6__C__rep1.jsonl
```

**2. Code Analyzer baseline** (needs Salesforce CLI and Java 11+)

```bash
npm install -g @salesforce/cli
sf plugins install code-analyzer
scripts/run_code_analyzer.sh
```

**3. Run an LLM on Bedrock** (needs AWS credentials and model access in eu-west-1)

```bash
pip install -r requirements.txt
python3 scripts/bedrock_runner.py --model-id <MODEL_ID> --condition C --rep 1 --region eu-west-1
python3 scripts/score2.py results/llm/<MODEL_ID>__C__rep1.jsonl
```

Condition E needs step 2 finished first, because it reads `results/code_analyzer/`.

---

## Categories

| Category | Vulnerability class | CWE |
|---|---|---|
| C1 | SOQL injection | CWE-89 |
| C2 | CRUD / FLS bypass | CWE-862 |
| C3 | Sharing misconfiguration | CWE-284 |
| C4 | Excessive permissions | CWE-250 |
| C5 | Guest user exposure | CWE-306 |

<details>
<summary>Full 30-scenario ground truth</summary>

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

> **Label revision:** the severity of C1-V01 was revised from High to Medium after the pilot. All results were scored against the current `ground_truth.json`.

</details>

<details>
<summary>Result files in results/llm/</summary>

File name pattern: `<model>__<condition>__rep<n>.jsonl`

**Amazon Bedrock** (`eu.*` profiles, eu-west-1): `eu.amazon.nova-2-lite-v1_0`, `eu.anthropic.claude-haiku-4-5-20251001-v1_0`, `eu.anthropic.claude-sonnet-4-6`

**Local Ollama:** `ollama_devstral_24b`, `ollama_gpt-oss_20b`, `ollama_qwen3-coder_30b`

Each model has C (rep1, rep2), D (rep1) and E (rep1) files, plus six full Bedrock reruns for D and E.

</details>

---

## Pilot

A 10-scenario pilot (5 categories x 1 vulnerable + 1 secure) was run first. It is not part of the dissertation analysis and its files are not included.
