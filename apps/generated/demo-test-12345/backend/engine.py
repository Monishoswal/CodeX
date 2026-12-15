"""Embedded deterministic automation engine for Real-time Solar Panel Energy Output Monitor with Battery Degradation Alerts."""

import json
from typing import Any

WORKFLOW_SPEC: dict[str, Any] = json.loads(r'''{
  "id": "solar_battery_monitor",
  "name": "Real-time Solar Panel Energy Output Monitor with Battery Degradation Alerts",
  "version": 1,
  "description": "A system that ingests live solar panel power data, tracks battery health metrics, displays current output on a dashboard, and notifies users when battery performance declines beyond defined thresholds.",
  "trigger": {
    "id": "trigger1",
    "type": "schedule",
    "config": {
      "interval_minutes": 1
    }
  },
  "inputs": [
    {
      "name": "solar_power",
      "data_type": "table",
      "table_schema": [
        {
          "name": "panel_id",
          "data_type": "string",
          "required": true,
          "description": null
        },
        {
          "name": "power_watts",
          "data_type": "number",
          "required": true,
          "description": null
        },
        {
          "name": "timestamp",
          "data_type": "date",
          "required": true,
          "description": null
        }
      ]
    },
    {
      "name": "battery_metrics",
      "data_type": "table",
      "table_schema": [
        {
          "name": "battery_id",
          "data_type": "string",
          "required": true,
          "description": null
        },
        {
          "name": "voltage",
          "data_type": "number",
          "required": true,
          "description": null
        },
        {
          "name": "current",
          "data_type": "number",
          "required": true,
          "description": null
        },
        {
          "name": "temperature",
          "data_type": "number",
          "required": true,
          "description": null
        },
        {
          "name": "state_of_charge",
          "data_type": "number",
          "required": true,
          "description": null
        },
        {
          "name": "capacity",
          "data_type": "number",
          "required": true,
          "description": null
        },
        {
          "name": "timestamp",
          "data_type": "date",
          "required": true,
          "description": null
        }
      ]
    },
    {
      "name": "degradation_thresholds",
      "data_type": "record",
      "table_schema": null
    }
  ],
  "nodes": [
    {
      "id": "node1",
      "type": "domain.ingest",
      "label": "Solar Power Ingest",
      "category": "ingest",
      "config": {
        "source": "sensor_stream"
      },
      "input_ports": [],
      "output_ports": [
        {
          "name": "solar_data",
          "data_type": "table",
          "table_schema": [
            {
              "name": "panel_id",
              "data_type": "string",
              "required": true,
              "description": null
            },
            {
              "name": "power_watts",
              "data_type": "number",
              "required": true,
              "description": null
            },
            {
              "name": "timestamp",
              "data_type": "date",
              "required": true,
              "description": null
            }
          ]
        }
      ]
    },
    {
      "id": "node2",
      "type": "domain.ingest",
      "label": "Battery Metrics Ingest",
      "category": "ingest",
      "config": {
        "source": "sensor_stream"
      },
      "input_ports": [
        {
          "name": "table",
          "data_type": "table",
          "table_schema": null
        }
      ],
      "output_ports": [
        {
          "name": "battery_data",
          "data_type": "table",
          "table_schema": [
            {
              "name": "battery_id",
              "data_type": "string",
              "required": true,
              "description": null
            },
            {
              "name": "voltage",
              "data_type": "number",
              "required": true,
              "description": null
            },
            {
              "name": "current",
              "data_type": "number",
              "required": true,
              "description": null
            },
            {
              "name": "temperature",
              "data_type": "number",
              "required": true,
              "description": null
            },
            {
              "name": "state_of_charge",
              "data_type": "number",
              "required": true,
              "description": null
            },
            {
              "name": "capacity",
              "data_type": "number",
              "required": true,
              "description": null
            },
            {
              "name": "timestamp",
              "data_type": "date",
              "required": true,
              "description": null
            }
          ]
        }
      ]
    },
    {
      "id": "node3",
      "type": "domain.calculate",
      "label": "Total Energy Output",
      "category": "calculate",
      "config": {},
      "input_ports": [
        {
          "name": "solar_data",
          "data_type": "table",
          "table_schema": null
        }
      ],
      "output_ports": [
        {
          "name": "total_output",
          "data_type": "number",
          "table_schema": null
        }
      ]
    },
    {
      "id": "node4",
      "type": "domain.calculate",
      "label": "Battery Health Computation",
      "category": "calculate",
      "config": {},
      "input_ports": [
        {
          "name": "battery_data",
          "data_type": "table",
          "table_schema": null
        }
      ],
      "output_ports": [
        {
          "name": "battery_health",
          "data_type": "table",
          "table_schema": [
            {
              "name": "battery_id",
              "data_type": "string",
              "required": true,
              "description": null
            },
            {
              "name": "health_score",
              "data_type": "number",
              "required": true,
              "description": null
            },
            {
              "name": "capacity_loss_percent",
              "data_type": "number",
              "required": true,
              "description": null
            },
            {
              "name": "timestamp",
              "data_type": "date",
              "required": true,
              "description": null
            }
          ]
        }
      ]
    },
    {
      "id": "node5",
      "type": "domain.verify",
      "label": "Degradation Evaluation",
      "category": "verify",
      "config": {},
      "input_ports": [
        {
          "name": "battery_health",
          "data_type": "table",
          "table_schema": null
        },
        {
          "name": "degradation_thresholds",
          "data_type": "record",
          "table_schema": null
        }
      ],
      "output_ports": [
        {
          "name": "degradation_alerts",
          "data_type": "table",
          "table_schema": [
            {
              "name": "battery_id",
              "data_type": "string",
              "required": true,
              "description": null
            },
            {
              "name": "alert",
              "data_type": "boolean",
              "required": true,
              "description": null
            },
            {
              "name": "timestamp",
              "data_type": "date",
              "required": true,
              "description": null
            }
          ]
        }
      ]
    },
    {
      "id": "node6",
      "type": "domain.output",
      "label": "Dashboard Update",
      "category": "output",
      "config": {},
      "input_ports": [
        {
          "name": "total_output",
          "data_type": "number",
          "table_schema": null
        },
        {
          "name": "battery_health",
          "data_type": "table",
          "table_schema": null
        }
      ],
      "output_ports": [
        {
          "name": "dashboard_state",
          "data_type": "record",
          "table_schema": null
        }
      ]
    },
    {
      "id": "node7",
      "type": "domain.notify",
      "label": "Degradation Alert Notification",
      "category": "notification",
      "config": {
        "channels": [
          "email",
          "sms",
          "push"
        ]
      },
      "input_ports": [
        {
          "name": "degradation_alerts",
          "data_type": "table",
          "table_schema": null
        }
      ],
      "output_ports": [
        {
          "name": "alert_sent",
          "data_type": "record",
          "table_schema": null
        }
      ]
    }
  ],
  "edges": [
    {
      "id": "e1",
      "from_node": "node1",
      "from_port": "solar_data",
      "to_node": "node3",
      "to_port": "solar_data"
    },
    {
      "id": "e2",
      "from_node": "node2",
      "from_port": "battery_data",
      "to_node": "node4",
      "to_port": "battery_data"
    },
    {
      "id": "e3",
      "from_node": "node3",
      "from_port": "total_output",
      "to_node": "node6",
      "to_port": "total_output"
    },
    {
      "id": "e4",
      "from_node": "node4",
      "from_port": "battery_health",
      "to_node": "node5",
      "to_port": "battery_health"
    },
    {
      "id": "e5",
      "from_node": "node4",
      "from_port": "battery_health",
      "to_node": "node6",
      "to_port": "battery_health"
    },
    {
      "id": "e6",
      "from_node": "node5",
      "from_port": "degradation_alerts",
      "to_node": "node7",
      "to_port": "degradation_alerts"
    }
  ],
  "outputs": [
    {
      "name": "dashboard_state",
      "data_type": "record",
      "table_schema": null
    },
    {
      "name": "alert_sent",
      "data_type": "record",
      "table_schema": null
    }
  ],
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
