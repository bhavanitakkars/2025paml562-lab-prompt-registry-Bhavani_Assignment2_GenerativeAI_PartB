
def calculate_percentile(values, percentile):
    """Calculate a percentile using linear interpolation."""
    if not values:
        return None

    sorted_values = sorted(values)

    if len(sorted_values) == 1:
        return round(sorted_values[0], 2)

    position = (len(sorted_values) - 1) * percentile / 100
    lower = int(position)
    upper = min(lower + 1, len(sorted_values) - 1)
    fraction = position - lower

    result = (
        sorted_values[lower] * (1 - fraction)
        + sorted_values[upper] * fraction
    )

    return round(result, 2)


def calculate_rate(results, field):
    """Calculate the percentage of successful cases."""
    available = [
        result[field]
        for result in results
        if result.get(field) is not None
    ]

    if not available:
        return None

    passed = sum(value is True for value in available)

    return round((passed / len(available)) * 100, 2)


def calculate_metrics(results):
    """
    Calculate evaluation metrics for a list of case results.

    Expected fields:
    first_pass_valid: bool
    repaired_valid: bool or None
    task_correct: bool or None
    rule_violations: integer
    latency_ms: number
    input_tokens: integer
    output_tokens: integer
    """

    if not results:
        raise ValueError("No evaluation results provided.")

    latencies = [
        result["latency_ms"]
        for result in results
        if result.get("latency_ms") is not None
    ]

    input_tokens = sum(
        result.get("input_tokens", 0) or 0
        for result in results
    )

    output_tokens = sum(
        result.get("output_tokens", 0) or 0
        for result in results
    )

    rule_violations = sum(
        result.get("rule_violations", 0) or 0
        for result in results
    )

    return {
        "total_cases": len(results),

        "schema_validity_first_pass_pct":
            calculate_rate(results, "first_pass_valid"),

        "schema_validity_after_repair_pct":
            calculate_rate(results, "repaired_valid"),

        "task_accuracy_pct":
            calculate_rate(results, "task_correct"),

        "total_rule_violations": rule_violations,

        "latency_p50_ms":
            calculate_percentile(latencies, 50),

        "latency_p95_ms":
            calculate_percentile(latencies, 95),

        "total_input_tokens": input_tokens,

        "total_output_tokens": output_tokens,

        "total_tokens": input_tokens + output_tokens,
    }


def calculate_metrics_by_prompt(results):
    """Calculate separate metrics for each prompt type."""

    grouped_results = {}

    for result in results:
        prompt_id = result["prompt_id"]

        grouped_results.setdefault(prompt_id, [])
        grouped_results[prompt_id].append(result)

    return {
        prompt_id: calculate_metrics(prompt_results)
        for prompt_id, prompt_results in grouped_results.items()
    }
