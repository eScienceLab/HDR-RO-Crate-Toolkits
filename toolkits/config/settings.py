import os 

from dotenv import load_dotenv

load_dotenv()

def _get_required_env(name: str) -> str:
    value = os.getenv(name)
    if not value:
        raise RuntimeError(f"Missing required environment variable: {name}")
    return value

ROCRATE_VALIDATION_API_URL = _get_required_env("ROCRATE_VALIDATION_API_URL")

ROCRATE_METADATA_FILENAME = "ro-crate-metadata.json"

TES_TASK_SCHEMA_ID = (
    "https://ga4gh.github.io/task-execution-schemas/openapi/"
    "task_execution_service.openapi.yaml#/components/schemas/tesTask"
)

TES_TASK_ID_SCHEMA_ID = (
    "https://ga4gh.github.io/task-execution-schemas/openapi/"
    "task_execution_service.openapi.yaml#/components/schemas/tesTask/properties/id"
)
