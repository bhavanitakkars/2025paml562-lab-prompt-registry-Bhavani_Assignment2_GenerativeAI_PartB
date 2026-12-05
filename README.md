# Enterprise Incident Management and Root Cause Analysis Assistant

## 1. Project Overview

This project implements a simulated enterprise Incident Management and Root Cause Analysis (RCA) Assistant using Large Language Models (LLMs).

The system supports four key tasks:

1. **Incident Extraction** – Extract structured incident information from unstructured incident descriptions.
2. **Severity Classification** – Classify incidents based on severity and category.
3. **Business Rule Validation** – Validate incident assignments and business rules.
4. **RCA Report Generation** – Generate structured root cause analysis reports and recommended actions.

The project uses synthetic incident data and does not contain confidential enterprise or customer information.

## 2. Technology Stack

- Python 3.11
- Pydantic v2 for input and output validation
- YAML for prompt configuration
- Ollama for local LLM inference
- Qwen 2.5 7B
- DeepSeek R1 7B
- GPT-OSS 20B
- Pandas for evaluation metrics and result analysis

## 3. Project Structure

```text
Assignment2_GenerativeAI_Part2/
│
├── registry/
│   ├── prompts/
│   │   ├── incident_extractor_v1.yaml
│   │   ├── incident_extractor_v2.yaml
│   │   ├── severity_classifier_v1.yaml
│   │   ├── severity_classifier_v2.yaml
│   │   ├── business_rule_validator_v1.yaml
│   │   ├── business_rule_validator_v2.yaml
│   │   ├── rca_report_generator_v1.yaml
│   │   └── rca_report_generator_v2.yaml
│   └── registry.py
│
├── schemas/
│   ├── incident_schemas.py
│   ├── severity_schemas.py
│   ├── business_rule_schemas.py
│   └── rca_schemas.py
│
├── data/
│   ├── golden_set.jsonl
│   ├── DATA_STATEMENT.md
│   └── prompt_token_counts.csv
│
├── eval/
│   ├── evaluate.py
│   ├── metrics.py
│   └── results/
│
├── models/
│   └── config.yaml
│
├── reports/
│   └── reflection.md
│
├── tests/
│   └── validate_golden_set.py
│
├── token_count.py
└── README.md
```

## 4. Environment Setup

The project uses Python 3.11 and a virtual environment.

Activate the virtual environment:

```powershell
.\.venv\Scripts\Activate.ps1
```

Install the required dependencies if they are not already installed:

```powershell
pip install pydantic pyyaml jinja2 pandas numpy transformers sentencepiece ollama
```

Ollama must be installed and running locally. The evaluated models are:

- `qwen2.5:7b`
- `deepseek-r1:7b`
- `gpt-oss:20b`

## 5. Prompt Registry

The prompt registry manages four distinct prompt roles.

Each role has two versions:

- v1.0.0 – Initial prompt version
- v2.0.0 – Improved prompt version

The registry supports semantic versioning and allows prompts to be retrieved by id, version and model:

```python
from registry.registry import PromptRegistry
reg = PromptRegistry()
entry = reg.get("incident_extractor", version="2.0.0", model="deepseek")  # adds model_variant and params
text = reg.render("incident_extractor", version="2.0.0", model="deepseek")
in_model, out_model = reg.resolve_schemas("incident_extractor")
```

Each prompt file has `model_variants` keyed by the model ids in `models/config.yaml` (`qwen`, `deepseek`, `gpt_oss`). The DeepSeek variant sets `strip_think_tags`, which the evaluation harness applies before parsing JSON.

The latest prompt version is used by default.

## 6. Structured Output Validation

Pydantic v2 schemas validate the inputs and outputs for all four tasks.

The schemas use constrained fields, enumerated values, and custom business-rule validators to improve output consistency.

The evaluation framework attempts one repair when the initial model response fails output validation.

## 7. Golden Dataset

The project includes a synthetic golden dataset containing 20 incident cases.

The dataset includes different difficulty levels and adversarial or edge cases.

Input and expected output structures are validated against the corresponding Pydantic schemas.

## 8. Model Evaluation

Three local model families are evaluated:

- Qwen 2.5 7B
- DeepSeek R1 7B
- GPT-OSS 20B

Evaluation metrics include:

- First-pass schema validity
- Schema validity after repair
- Structured field accuracy
- Business-rule violation count
- P50 and P95 latency
- Input, output, and total token usage

Results and per-case evaluation logs are stored under `eval/results/`.

Free-text outputs require additional rubric-based review and are not automatically counted as correct.

## 9. Prompt Version Comparison

The incident extractor was evaluated using both prompt versions on the same six cases.

| Metric | v1.0.0 | v2.0.0 |
|---|---:|---:|
| First-pass schema validity | 0% | 83.33% |
| Schema validity after repair | 50% | 100% |
| Structured field accuracy | 55.56% | 100% |
| Median latency | 86.97 sec | 42.50 sec |

The results show improved structured extraction and schema compliance with prompt version 2.0.0.

## 10. Reproducibility

The evaluation configuration specifies a fixed temperature of 0 and seed of 42.

Model configuration, evaluation scripts, golden data, and generated results are included in the project structure.

Refer to `models/config.yaml` for model configuration details.

## 11. Limitations

- The golden dataset contains only 20 synthetic cases.
- Free-text quality requires manual or rubric-based evaluation.
- Local inference latency depends on available hardware and model size.
- Business-rule decisions should be independently validated using deterministic application logic before being used in production.

## 12. Future Improvements

- Expand the golden dataset with more incident scenarios.
- Introduce deterministic business-rule validation.
- Add rubric-based evaluation for generated RCA reports.
- Perform task-specific model comparisons.
- Improve inference latency and production monitoring.

## 13. Reflection

Project learnings, model observations, limitations, and future improvements are documented in `reports/reflection.md`.

## 14. Reproduce the Evaluation

```powershell
# Full 20-case golden set for one model (ids from models/config.yaml: qwen, deepseek, gpt_oss)
python eval/evaluate.py --model gpt_oss

# Prompt version comparison (incident_extractor only, six cases)
python eval/evaluate.py --model qwen --prompt-version 1.0.0
python eval/evaluate.py --model qwen --prompt-version 2.0.0

# Golden set schema check and prompt token counts
python tests/validate_golden_set.py
python token_count.py
```

The full 20-case Qwen result log is not included (it was overwritten); run `python eval/evaluate.py --model qwen` to regenerate it.

Without `--prompt-version` each run writes `eval/results/<model>_results.jsonl` and `<model>_summary.csv`.
With `--prompt-version` the files are named `<model>_incident_extractor_v<N>_*` so full-set logs are not overwritten.

## 15. AI Assistant Declaration

AI coding assistants were used for boilerplate (registry loader, metrics helpers, formatting of this report).
The prompts, business rules, golden set and analysis are the author's own work.
