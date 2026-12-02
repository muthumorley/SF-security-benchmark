# Archived result files

These files are **not part of the dissertation dataset**. They are:

1. **Empty files (0 scenarios)** — failed endpoint attempts:
   - `amazon.nova-2-lite-v1_0__*` — wrong endpoint (no eu. prefix)
   - `anthropic.claude-*` (no eu. prefix) — wrong endpoint

2. **Partial files (10 scenarios)** — pilot-phase runs:
   - `amazon.nova-lite-v1_0__*` — pilot model (not in dissertation)
   - `us.anthropic.*` — wrong region, only 10 scenarios
   - `ollama_*__rep2/rep3` for D/E conditions — partial reruns

The dissertation dataset uses only the 24 full 30-scenario files in `results/llm/`.
