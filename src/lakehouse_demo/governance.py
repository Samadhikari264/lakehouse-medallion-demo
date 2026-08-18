"""Validator for the Unity-Catalog-style governance config."""
from __future__ import annotations

from pathlib import Path

import yaml

REQUIRED_TABLE_KEYS = {"name", "tags"}
REQUIRED_SCHEMA_KEYS = {"name", "tables", "grants"}
VALID_PERMISSIONS = {"SELECT", "MODIFY"}


class GovernanceConfigError(ValueError):
    pass


def load_and_validate(path: str | Path) -> dict:
    data = yaml.safe_load(Path(path).read_text())

    if "catalog" not in data or "schemas" not in data:
        raise GovernanceConfigError("config must define 'catalog' and 'schemas'")

    for schema in data["schemas"]:
        missing = REQUIRED_SCHEMA_KEYS - schema.keys()
        if missing:
            raise GovernanceConfigError(f"schema '{schema.get('name')}' missing keys: {missing}")

        table_names = [t["name"] for t in schema["tables"]]
        if len(table_names) != len(set(table_names)):
            raise GovernanceConfigError(f"schema '{schema['name']}' has duplicate table names")

        for table in schema["tables"]:
            missing_table_keys = REQUIRED_TABLE_KEYS - table.keys()
            if missing_table_keys:
                raise GovernanceConfigError(f"table '{table.get('name')}' missing keys: {missing_table_keys}")

        for grant in schema["grants"]:
            if grant.get("permission") not in VALID_PERMISSIONS:
                raise GovernanceConfigError(
                    f"schema '{schema['name']}' grant has invalid permission: {grant.get('permission')}"
                )

    return data
