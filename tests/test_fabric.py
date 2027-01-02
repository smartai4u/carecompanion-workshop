"""Offline checks for Lab 12: the data, the ontology specification and the guide agree."""

import json
import re
import sys
from datetime import date
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from generate_fabric_data import answers, build  # noqa: E402

SPEC = json.loads((ROOT / "fabric" / "ontology_spec.json").read_text(encoding="utf-8"))
GUIDE = (ROOT / "docs" / "labs" / "12-fabric-ontology.md").read_text(encoding="utf-8")
TODAY = date(2027, 3, 1)
TABLES = build(TODAY)
ENTITY = {e["name"]: e for e in SPEC["entities"]}


def columns(table):
    return set(TABLES[table][0])


@pytest.mark.parametrize("entity", SPEC["entities"], ids=lambda e: e["name"])
def test_entity_has_a_unique_string_key(entity):
    keys = [row[entity["key"]] for row in TABLES[entity["table"]]]
    assert all(isinstance(k, str) and k for k in keys) and len(keys) == len(set(keys))
    assert entity["display"] in columns(entity["table"])


def test_column_and_table_names_are_safe_for_load_to_tables():
    for table, rows in TABLES.items():
        assert re.fullmatch(r"[a-z0-9_]+", table)
        assert all(re.fullmatch(r"[a-z0-9_]+", name) for name in rows[0])


@pytest.mark.parametrize("link", SPEC["relationships"], ids=lambda r: r["name"])
def test_relationship_joins_real_values(link):
    origin, target = ENTITY[link["origin"]], ENTITY[link["target"]]
    left = {row[link["origin_property"]] for row in TABLES[origin["table"]]}
    right = {row[link["target_property"]] for row in TABLES[target["table"]]}
    # The side that is not the entity key is the foreign key: every value must resolve.
    if link["origin_property"] == origin["key"]:
        assert right <= left
    else:
        assert left <= right


def test_relationship_names_are_unique():
    names = [r["name"] for r in SPEC["relationships"]]
    assert len(names) == len(set(names))


def test_time_series_columns_exist():
    series = SPEC["time_series"]
    assert {series["join"], series["timestamp"], *series["values"]} <= columns(series["table"])


def test_planted_scenarios_are_present():
    result = list(answers(TABLES, TODAY).values())
    gaps, occupancy, apixaban, affected, outstanding, low_oxygen = result
    assert [g.split(":")[0] for g in gaps] == ["Chen Wei", "Grace Kim"]
    assert len(occupancy) == 4
    assert {"Maria Rivera"} < set(apixaban)
    assert any("Maria Rivera" in a for a in affected)
    assert any("Chen Wei" in o for o in outstanding)
    assert len(low_oxygen) == 1


def test_data_is_repeatable():
    assert build(TODAY) == TABLES


def test_guide_covers_every_entity_and_relationship():
    for entity in SPEC["entities"]:
        assert f"| {entity['name']} | `{entity['table']}` | `{entity['key']}` |" in GUIDE
    for link in SPEC["relationships"]:
        assert f"| `{link['name']}` | {link['origin']} | " in GUIDE
