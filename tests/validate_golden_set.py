
import sys
import json
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))



from registry.registry import PromptRegistry

REGISTRY = PromptRegistry()


def validate_golden_set():
    file_path = PROJECT_ROOT / "data" / "golden_set.jsonl"

    input_passed = 0
    output_passed = 0
    failed = 0
    total = 0

    with open(file_path, "r", encoding="utf-8") as file:
        for line_number, line in enumerate(file, start=1):

            if not line.strip():
                continue

            total += 1

            try:
                case = json.loads(line)

                case_id = case["case_id"]
                prompt_id = case["prompt_id"]

                input_schema, output_schema = REGISTRY.resolve_schemas(prompt_id)

                input_schema.model_validate(case["input"])
                input_passed += 1

                output_schema.model_validate(
                    case["expected_output"]
                )
                output_passed += 1

                print(f"PASS: {case_id} - Input and output valid")

            except Exception as error:
                failed += 1
                print(f"FAIL: Line {line_number}")
                print("Reason:", error)

    print("\nGolden Dataset Validation Summary")
    print("---------------------------------")
    print("Total cases:", total)
    print("Input validations passed:", input_passed)
    print("Output validations passed:", output_passed)
    print("Failed cases:", failed)

    if failed == 0 and total >= 20:
        print("\nSUCCESS: All golden cases passed!")
    else:
        print("\nWARNING: Review failed cases and dataset coverage.")


if __name__ == "__main__":
    validate_golden_set()
