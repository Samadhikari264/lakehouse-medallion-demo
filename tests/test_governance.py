from pathlib import Path

import pytest
import yaml

from lakehouse_demo.governance import GovernanceConfigError, load_and_validate

CONFIG_PATH = Path(__file__).parent.parent / "governance" / "catalog_config.yaml"


def test_valid_config_loads():
    data = load_and_validate(CONFIG_PATH)
    assert data["catalog"] == "retail_demo"
    assert len(data["schemas"]) == 3


def test_duplicate_table_names_raise(tmp_path):
    broken = {
        "catalog": "x",
        "schemas": [
            {
                "name": "bronze",
                "tables": [{"name": "t1", "tags": {}}, {"name": "t1", "tags": {}}],
                "grants": [],
            }
        ],
    }
    path = tmp_path / "broken.yaml"
    path.write_text(yaml.dump(broken))
    with pytest.raises(GovernanceConfigError):
        load_and_validate(path)


def test_invalid_permission_raises(tmp_path):
    broken = {
        "catalog": "x",
        "schemas": [
            {
                "name": "bronze",
                "tables": [{"name": "t1", "tags": {}}],
                "grants": [{"role": "analyst", "permission": "DROP_TABLE"}],
            }
        ],
    }
    path = tmp_path / "broken.yaml"
    path.write_text(yaml.dump(broken))
    with pytest.raises(GovernanceConfigError):
        load_and_validate(path)
