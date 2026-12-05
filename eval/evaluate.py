
import argparse
import csv
import json
import re
import sys
import time
from datetime import datetime
from pathlib import Path

import ollama
import yaml

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from registry.registry import PromptRegistry
from schemas.incident_schemas import IncidentInput, IncidentOutput
from schemas.severity_schemas import SeverityInput, SeverityOutput
from schemas.business_rule_schemas import (
    BusinessRuleInput,
    BusinessRuleOutput,
)
from schemas.rca_schemas import RCAInput, RCAOutput
from eval.metrics import calculate_metrics


DATASET_PATH = PROJECT_ROOT / "data" / "golden_set.jsonl"
CONFIG_PATH = PROJECT_ROOT / "models" / "config.yaml"
RESULTS_DIR = PROJECT_ROOT / "eval" / "results"


SCHEMAS = {
    "incident_extractor": (IncidentInput, IncidentOutput),
    "severity_classifier": (SeverityInput, SeverityOutput),
    "business_rule_validator": (
        BusinessRuleInput,
        BusinessRuleOutput,
    ),
    "rca_report_generator": (RCAInput, RCAOutput),
}


# Fields suitable for deterministic structured comparison.
STRUCTURED_FIELDS = {
    "incident_extractor": [
        "incident_id",
        "affected_users",
        "status",
    ],
    "severity_classifier": [
        "severity",
        "category",
        "escalation_required",
    ],
    "business_rule_validator": [
        "compliant",
        "recommended_team",
    ],
    "rca_report_generator": [
        "priority",
    ],
}


# Text fields are retained for human/rubric-based review.
TEXT_FIELDS = {
    "incident_extractor": [
        "title",
        "affected_service",
        "description",
        "reported_timestamp",
        "business_impact",
    ],
    "severity_classifier": [
        "justification",
    ],
    "business_rule_validator": [
        "violations",
        "action_required",
    ],
    "rca_report_generator": [
        "incident_summary",
        "root_cause",
        "contributing_factors",
        "corrective_actions",
        "preventive_actions",
    ],
}


def load_dataset():
    cases = []

    with open(DATASET_PATH, encoding="utf-8") as file:
        for line in file:
            if line.strip():
                cases.append(json.loads(line))

    return cases


def load_config():
    with open(CONFIG_PATH, encoding="utf-8") as file:
        return yaml.safe_load(file)


def extract_json(response_text):
    """Extract a JSON object from a model response."""
    text = response_text.strip()

    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass

    start = text.find("{")
    end = text.rfind("}")

    if start == -1 or end == -1 or end <= start:
        raise ValueError("No JSON object found in model response.")

    return json.loads(text[start:end + 1])


def normalize_value(value):
    """Normalize simple values for structured comparison."""
    if isinstance(value, str):
        return value.strip().casefold()

    return value


def evaluate_structured_fields(prompt_id, actual, expected):
    """
    Compare deterministic fields against the golden expected output.

    Returns field-level results and accuracy.
    """
    fields = STRUCTURED_FIELDS.get(prompt_id, [])

    if not fields:
        return {
            "structured_field_results": {},
            "structured_field_accuracy_pct": None,
            "structured_fields_checked": 0,
            "structured_fields_correct": 0,
        }

    field_results = {}

    for field in fields:
        actual_value = actual.get(field)
        expected_value = expected.get(field)

        field_results[field] = (
            normalize_value(actual_value)
            == normalize_value(expected_value)
        )

    correct_count = sum(field_results.values())
    total_count = len(fields)

    return {
        "structured_field_results": field_results,
        "structured_field_accuracy_pct": round(
            (correct_count / total_count) * 100, 2
        ),
        "structured_fields_checked": total_count,
        "structured_fields_correct": correct_count,
    }


def get_text_review_fields(prompt_id, actual):
    """
    Return text fields for manual/rubric-based review.

    These fields are deliberately not marked correct automatically.
    """
    fields = TEXT_FIELDS.get(prompt_id, [])

    return {
        field: actual.get(field)
        for field in fields
    }


def call_model(model_tag, messages, temperature, seed, max_tokens):
    start_time = time.perf_counter()

    response = ollama.chat(
        model=model_tag,
        messages=messages,
        format="json",
        options={
            "temperature": temperature,
            "seed": seed,
            "num_predict": max_tokens,
        },
    )

    latency_ms = (time.perf_counter() - start_time) * 1000

    return (
        response["message"]["content"],
        latency_ms,
        response.get("prompt_eval_count", 0) or 0,
        response.get("eval_count", 0) or 0,
    )


def evaluate_case(case, model, registry, prompt_version=None):
    prompt_id = case["prompt_id"]

    if prompt_id not in SCHEMAS:
        raise ValueError(f"Unknown prompt ID: {prompt_id}")

    input_schema, output_schema = SCHEMAS[prompt_id]

    # Validate the supplied golden-set input.
    validated_input = input_schema.model_validate(case["input"])

    # Retrieve the latest registered prompt version.
    prompt_metadata = registry.get(prompt_id, prompt_version)
    prompt_template = prompt_metadata["template"]

    user_message = (
        "Process the following input according to your instructions.\n\n"
        "INPUT JSON:\n"
        + json.dumps(
            validated_input.model_dump(),
            ensure_ascii=False,
            indent=2,
        )
        + "\n\nReturn only a JSON object matching your required output schema."
    )

    messages = [
        {
            "role": "system",
            "content": prompt_template,
        },
        {
            "role": "user",
            "content": user_message,
        },
    ]

    response_text, latency, input_tokens, output_tokens = call_model(
        model["model_tag"],
        messages,
        model["temperature"],
        model["seed"],
        model["max_tokens"],
    )

    first_pass_valid = False
    repaired_valid = None
    repair_latency = 0
    repair_input_tokens = 0
    repair_output_tokens = 0
    repair_attempted = False
    error_message = None
    parsed_output = None

    # First-pass JSON and Pydantic validation.
    try:
        parsed_output = extract_json(response_text)
        validated_output = output_schema.model_validate(parsed_output)

        first_pass_valid = True
        repaired_valid = True
        parsed_output = validated_output.model_dump()

    except Exception as error:
        error_message = str(error)
        repair_attempted = True

        repair_messages = [
            {
                "role": "system",
                "content": (
                    "You repair invalid JSON responses. "
                    "Return only a corrected JSON object. "
                    "Do not invent information."
                ),
            },
            {
                "role": "user",
                "content": (
                    f"Required schema:\n"
                    f"{json.dumps(output_schema.model_json_schema(), indent=2)}"
                    f"\n\nOriginal response:\n{response_text}"
                    f"\n\nValidation error:\n{error_message}"
                ),
            },
        ]

        try:
            (
                repaired_text,
                repair_latency,
                repair_input_tokens,
                repair_output_tokens,
            ) = call_model(
                model["model_tag"],
                repair_messages,
                0.0,
                model["seed"],
                model["max_tokens"],
            )

            repaired_data = extract_json(repaired_text)
            validated_output = output_schema.model_validate(repaired_data)

            repaired_valid = True
            parsed_output = validated_output.model_dump()

        except Exception as repair_error:
            repaired_valid = False
            error_message += f"\nRepair failed: {repair_error}"

    expected_output = case["expected_output"]

    # Exact match is retained as a baseline metric.
    exact_match = None

    # Structured fields are compared independently.
    structured_evaluation = {
        "structured_field_results": {},
        "structured_field_accuracy_pct": None,
        "structured_fields_checked": 0,
        "structured_fields_correct": 0,
    }

    # Free-text fields are recorded for manual/rubric-based review.
    text_review_fields = {}

    if parsed_output is not None:
        exact_match = parsed_output == expected_output

        structured_evaluation = evaluate_structured_fields(
            prompt_id,
            parsed_output,
            expected_output,
        )

        text_review_fields = get_text_review_fields(
            prompt_id,
            parsed_output,
        )

    # Count violations returned by the business-rule validator.
    rule_violations = 0

    if (
        prompt_id == "business_rule_validator"
        and parsed_output is not None
    ):
        rule_violations = len(parsed_output.get("violations", []))

    return {
        "case_id": case["case_id"],
        "prompt_id": prompt_id,
        "prompt_version": prompt_metadata["version"],
        "model": model["id"],
        "model_tag": model["model_tag"],

        "first_pass_valid": first_pass_valid,
        "repair_attempted": repair_attempted,
        "repaired_valid": repaired_valid,

        "exact_match": exact_match,

        "task_correct": None,
        "task_accuracy_note": (
            "Requires manual/rubric-based assessment of text fields. "
            "Structured field accuracy is reported separately."
        ),

        **structured_evaluation,

        "text_review_fields": text_review_fields,

        "rule_violations": rule_violations,

        "latency_ms": round(latency + repair_latency, 2),

        "input_tokens": (
            input_tokens + repair_input_tokens
        ),

        "output_tokens": (
            output_tokens + repair_output_tokens
        ),

        "error": error_message,
        "model_output": parsed_output,
        "expected_output": expected_output,
    }


def main():
    parser = argparse.ArgumentParser(
        description="Evaluate registered prompts using local Ollama models."
    )

    parser.add_argument(
        "--model",
        required=True,
        help="Model ID from models/config.yaml",
    )

    parser.add_argument(
        "--limit",
        type=int,
        default=None,
        help="Number of cases to evaluate",
    )
    parser.add_argument(
    "--prompt-version",
    type=str,
    default=None,
    help="Specific prompt version, such as 1.0.0 or 2.0.0",
    )

    args = parser.parse_args()

    config = load_config()

    model = next(
        (
            item for item in config["models"]
            if item["id"] == args.model
        ),
        None,
    )

    if model is None:
        raise ValueError(f"Model ID not found: {args.model}")

    
    registry = PromptRegistry()
    cases = load_dataset()

    if args.prompt_version:
        cases = [
            case for case in cases
            if case["prompt_id"] == "incident_extractor"
        ]

        print(
            f"Comparing Incident Extractor "
            f"version {args.prompt_version}"
        )

    if args.limit is not None:
        cases = cases[:args.limit]

    RESULTS_DIR.mkdir(parents=True, exist_ok=True)

    results = []

    print(f"Model: {model['name']}")
    print(f"Cases to evaluate: {len(cases)}")
    print("-" * 45)

    for index, case in enumerate(cases, start=1):
        print(
            f"[{index}/{len(cases)}] "
            f"Evaluating {case['case_id']} - {case['prompt_id']}"
        )

        try:
            result = evaluate_case(
    case, model, registry, args.prompt_version
)

        except Exception as error:
            result = {
                "case_id": case["case_id"],
                "prompt_id": case.get("prompt_id"),
                "model": model["id"],
                "model_tag": model["model_tag"],
                "first_pass_valid": False,
                "repair_attempted": False,
                "repaired_valid": False,
                "exact_match": None,
                "task_correct": None,
                "structured_field_results": {},
                "structured_field_accuracy_pct": None,
                "structured_fields_checked": 0,
                "structured_fields_correct": 0,
                "text_review_fields": {},
                "rule_violations": 0,
                "latency_ms": 0,
                "input_tokens": 0,
                "output_tokens": 0,
                "error": str(error),
                "model_output": None,
                "expected_output": case.get("expected_output"),
            }

        results.append(result)

        print(
            "First pass valid:",
            result["first_pass_valid"],
            "| Repair valid:",
            result["repaired_valid"],
            "| Exact match:",
            result["exact_match"],
            "| Structured accuracy:",
            result["structured_field_accuracy_pct"],
        )

    # Save detailed per-case JSONL.
    jsonl_path = RESULTS_DIR / f"{model['id']}_results.jsonl"

    with open(jsonl_path, "w", encoding="utf-8") as file:
        for result in results:
            file.write(
                json.dumps(result, ensure_ascii=False) + "\n"
            )

    # Calculate overall metrics.
    summary = calculate_metrics(results)

    summary["model"] = model["id"]
    summary["model_tag"] = model["model_tag"]

    # Additional evaluation metrics.
    exact_match_results = [
        result["exact_match"]
        for result in results
        if result["exact_match"] is not None
    ]

    summary["exact_match_pct"] = (
        round(
            sum(exact_match_results)
            / len(exact_match_results) * 100,
            2,
        )
        if exact_match_results
        else None
    )

    structured_correct = sum(
        result["structured_fields_correct"]
        for result in results
    )

    structured_checked = sum(
        result["structured_fields_checked"]
        for result in results
    )

    summary["structured_field_accuracy_pct"] = (
        round(
            structured_correct / structured_checked * 100,
            2,
        )
        if structured_checked
        else None
    )

    summary["structured_fields_checked"] = structured_checked
    summary["structured_fields_correct"] = structured_correct

    summary["text_fields_requiring_review"] = sum(
        len(result["text_review_fields"])
        for result in results
    )

    summary["task_accuracy_note"] = (
        "Text fields require rubric-based review; "
        "they are not automatically counted as correct."
    )

    csv_path = RESULTS_DIR / f"{model['id']}_summary.csv"

    with open(csv_path, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(
            file,
            fieldnames=list(summary.keys()),
        )
        writer.writeheader()
        writer.writerow(summary)

    print("\nEvaluation summary")
    print(json.dumps(summary, indent=2))

    print("\nDetailed results:", jsonl_path)
    print("Summary CSV:", csv_path)


if __name__ == "__main__":
    main()
