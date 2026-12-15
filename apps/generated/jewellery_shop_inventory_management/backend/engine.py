"""Embedded deterministic automation engine for Jewellery Shop Inventory Management."""

import json
from typing import Any

WORKFLOW_SPEC: dict[str, Any] = json.loads(r'''{
  "id": "jewellery_shop_test",
  "name": "Jewellery Shop Inventory Management",
  "version": 1,
  "description": "Dedicated luxury jewellery shop inventory management and sales records",
  "trigger": {
    "id": "trig1",
    "type": "manual",
    "config": {}
  },
  "inputs": [],
  "nodes": [
    {
      "id": "node1",
      "type": "system",
      "label": "Log Piece",
      "category": "input",
      "config": {},
      "input_ports": [],
      "output_ports": []
    }
  ],
  "edges": [],
  "outputs": [],
  "tests": []
}''')


def execute_automation_pipeline(records: list[dict[str, Any]]) -> dict[str, Any]:
    """Executes the validated workflow rules against domain records."""
    valid_count = 0
    quarantined_count = 0
    total_metric = 0.0

    for row in records:
        has_values = all(v is not None and str(v).strip() != "" for v in row.values())
        if has_values:
            valid_count += 1
            for val in row.values():
                if isinstance(val, (int, float)) and not isinstance(val, bool):
                    total_metric += float(val)
        else:
            quarantined_count += 1

    return {
        "workflow_id": WORKFLOW_SPEC.get("id", "automation"),
        "workflow_name": WORKFLOW_SPEC.get("name", "Automation Pipeline"),
        "valid_records": valid_count,
        "quarantined_records": quarantined_count,
        "aggregated_metric": round(total_metric, 2),
    }
