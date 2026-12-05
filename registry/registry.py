import importlib
import re
import sys
from pathlib import Path

import yaml

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_PROMPTS_DIR = Path(__file__).resolve().parent / "prompts"

# Variant keys that may override default_params for a given model.
PARAM_OVERRIDES = ("temperature", "max_tokens", "seed")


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

    def __init__(self, prompts_dir=None):
        self.prompts_dir = Path(prompts_dir) if prompts_dir else DEFAULT_PROMPTS_DIR
        self.prompts = {}
        self.load_prompts()

    # ---------- validation ----------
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

        if not isinstance(prompt["model_variants"], dict):
            raise ValueError(
                f"model_variants must be a mapping of model id to settings in {file_path}"
            )

        for model_id, settings in prompt["model_variants"].items():
            if not isinstance(settings, dict):
                raise ValueError(
                    f"Variant '{model_id}' must be a mapping in {file_path}"
                )

        if not isinstance(prompt["default_params"], dict):
            raise ValueError(
                f"default_params must be a dictionary in {file_path}"
            )

        if not isinstance(prompt["template"], str) or not prompt["template"].strip():
            raise ValueError(
                f"Prompt template cannot be empty in {file_path}"
            )

        for field in ("input_schema", "output_schema"):
            if "." not in prompt[field]:
                raise ValueError(
                    f"{field} must be a dotted path such as "
                    f"'schemas.incident_schemas.IncidentInput' in {file_path}"
                )

    def version_key(self, version):
        return tuple(int(part) for part in version.split("."))

    # ---------- loading ----------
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

    # ---------- retrieval API ----------
    def get(self, prompt_id, version=None, model=None):
        """Return a prompt entry.

        With ``model`` set, the result also carries ``model_variant`` (the
        model-specific settings) and ``params`` (default_params with the
        variant's temperature/max_tokens/seed overrides applied).
        """
        if prompt_id not in self.prompts:
            raise ValueError(f"Prompt not found: {prompt_id}")

        available_versions = self.prompts[prompt_id]

        if version is None:
            version = max(available_versions, key=self.version_key)

        if version not in available_versions:
            raise ValueError(
                f"Version {version} not found for prompt {prompt_id}"
            )

        entry = available_versions[version]

        if model is None:
            return entry

        variants = entry["model_variants"]
        if model not in variants:
            raise ValueError(
                f"No variant for model '{model}' in {prompt_id} v{version}. "
                f"Available: {sorted(variants)}"
            )

        variant = variants[model]
        params = dict(entry["default_params"])
        params.update({k: v for k, v in variant.items() if k in PARAM_OVERRIDES})

        resolved = dict(entry)
        resolved["model"] = model
        resolved["model_variant"] = variant
        resolved["params"] = params
        return resolved

    def render(self, prompt_id, version=None, model=None, **variables):
        """Render the template. Plain-text templates are returned unchanged;
        templates with Jinja2 placeholders are rendered with ``variables``."""
        template = self.get(prompt_id, version, model)["template"]

        if "{{" not in template and "{%" not in template:
            return template

        from jinja2 import Environment, StrictUndefined

        return Environment(undefined=StrictUndefined).from_string(template).render(**variables)

    def resolve_schemas(self, prompt_id, version=None):
        """Import and return (input_model, output_model) for a prompt."""
        entry = self.get(prompt_id, version)

        if str(PROJECT_ROOT) not in sys.path:
            sys.path.insert(0, str(PROJECT_ROOT))

        models = []
        for field in ("input_schema", "output_schema"):
            module_name, class_name = entry[field].rsplit(".", 1)
            module = importlib.import_module(module_name)
            models.append(getattr(module, class_name))

        return tuple(models)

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
