
from pathlib import Path
import re
import yaml


class PromptRegistry:

    REQUIRED_FIELDS = [
        "id",
        "version",
        "owner",
        "description",
        "task_type",
        "input_schema",
        "output_schema",
        "template",
        "model_variants",
        "default_params",
        "changelog",
        "created_at",
    ]

    SEMVER_PATTERN = re.compile(r"^(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)$")

    def __init__(self, prompts_dir="registry/prompts"):
        self.prompts_dir = Path(prompts_dir)
        self.prompts = {}
        self.load_prompts()

    def validate_version(self, version, file_path):
        if not isinstance(version, str) or not self.SEMVER_PATTERN.match(version):
            raise ValueError(
                f"Invalid semantic version '{version}' in {file_path}"
            )

    def validate_metadata(self, prompt, file_path):
        if not isinstance(prompt, dict):
            raise ValueError(f"Invalid YAML structure: {file_path}")

        missing_fields = [
            field for field in self.REQUIRED_FIELDS
            if field not in prompt
        ]

        if missing_fields:
            raise ValueError(
                f"{file_path} is missing fields: {missing_fields}"
            )

        for field in self.REQUIRED_FIELDS:
            if prompt[field] is None:
                raise ValueError(
                    f"Field '{field}' cannot be empty in {file_path}"
                )

        self.validate_version(prompt["version"], file_path)

        if not isinstance(prompt["model_variants"], list):
            raise ValueError(
                f"model_variants must be a list in {file_path}"
            )

        if not isinstance(prompt["default_params"], dict):
            raise ValueError(
                f"default_params must be a dictionary in {file_path}"
            )

        if not isinstance(prompt["template"], str) or not prompt["template"].strip():
            raise ValueError(
                f"Prompt template cannot be empty in {file_path}"
            )

    def version_key(self, version):
        return tuple(int(part) for part in version.split("."))

    def load_prompts(self):
        if not self.prompts_dir.exists():
            raise FileNotFoundError(
                f"Prompt directory not found: {self.prompts_dir}"
            )

        for file_path in sorted(self.prompts_dir.glob("*.yaml")):
            with open(file_path, "r", encoding="utf-8") as file:
                prompt = yaml.safe_load(file)

            self.validate_metadata(prompt, file_path)

            prompt_id = prompt["id"]
            version = prompt["version"]

            self.prompts.setdefault(prompt_id, {})

            if version in self.prompts[prompt_id]:
                raise ValueError(
                    f"Duplicate version {version} for prompt {prompt_id}"
                )

            self.prompts[prompt_id][version] = prompt

    def get(self, prompt_id, version=None):
        if prompt_id not in self.prompts:
            raise ValueError(f"Prompt not found: {prompt_id}")

        available_versions = self.prompts[prompt_id]

        if version is None:
            version = max(
                available_versions,
                key=self.version_key
            )

        if version not in available_versions:
            raise ValueError(
                f"Version {version} not found for prompt {prompt_id}"
            )

        return available_versions[version]

    def list_prompts(self):
        return [
            prompt
            for versions in self.prompts.values()
            for prompt in versions.values()
        ]

    def list_versions(self, prompt_id):
        if prompt_id not in self.prompts:
            raise ValueError(f"Prompt not found: {prompt_id}")

        return sorted(
            self.prompts[prompt_id].keys(),
            key=self.version_key
        )
