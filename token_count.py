
from pathlib import Path
import yaml
import csv

PROMPTS_DIR = Path("registry/prompts")
OUTPUT_FILE = Path("data/prompt_token_counts.csv")

# Initial tokenizer for consistent prompt-size measurement.
# We will later use the exact tokenizer for each evaluated model.
TOKENIZER_NAME = "Qwen/Qwen2.5-0.5B-Instruct"


def main():
    from transformers import AutoTokenizer

    print("Loading tokenizer:", TOKENIZER_NAME)
    tokenizer = AutoTokenizer.from_pretrained(TOKENIZER_NAME)

    results = []

    for file_path in sorted(PROMPTS_DIR.glob("*.yaml")):
        with open(file_path, "r", encoding="utf-8") as file:
            prompt = yaml.safe_load(file)

        template = prompt["template"]
        token_count = len(
            tokenizer.encode(template, add_special_tokens=False)
        )

        results.append({
            "prompt_id": prompt["id"],
            "version": prompt["version"],
            "file": file_path.name,
            "token_count": token_count
        })

        print(
            f"{prompt['id']} v{prompt['version']}: "
            f"{token_count} tokens"
        )

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

    with open(OUTPUT_FILE, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(
            file,
            fieldnames=[
                "prompt_id",
                "version",
                "file",
                "token_count"
            ]
        )
        writer.writeheader()
        writer.writerows(results)

    latest_versions = {}
    for result in results:
        prompt_id = result["prompt_id"]
        if (
            prompt_id not in latest_versions
            or tuple(map(int, result["version"].split(".")))
            > tuple(map(int, latest_versions[prompt_id]["version"].split(".")))
        ):
            latest_versions[prompt_id] = result

    total_tokens = sum(
        item["token_count"] for item in latest_versions.values()
    )

    print("\nLatest prompt version counts:")
    for prompt_id, result in latest_versions.items():
        print(f"{prompt_id}: {result['token_count']} tokens")

    print("\nTotal tokens across four latest prompts:", total_tokens)
    print("Minimum required per prompt: 500")
    print("Minimum combined requirement: 4000")
    print("CSV saved to:", OUTPUT_FILE)


if __name__ == "__main__":
    main()
