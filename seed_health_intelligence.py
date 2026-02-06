#!/usr/bin/env python3
"""
Seed script for Health Intelligence demo data.
Creates Diagnostic Collection Lists, Data Parsers, and Health Check Rules
based on the PRD specifications.
"""
import asyncio
import httpx

BASE_URL = "http://localhost:8000/api/v1"

# Diagnostic Data Collection List - Optics Transceiver Diagnostics
OPTICS_COLLECTION = {
    "collection_id": "2000001",
    "name": "OPTICS_TRANSCEIVER_DIAGNOSTICS",
    "version": "1.2.0",
    "description": """Comprehensive diagnostic data collection for optical transceiver modules.
Collects DOM (Digital Optical Monitoring) data, interface counters,
and transceiver inventory information for health assessment.""",
    "category": "hardware",
    "component": "OPTICS",
    "product_ids": ["8201-SYS", "8202-SYS", "8808-SYS", "NCS-55A1-36H-SE-S"],
    "os_types": ["IOS-XR"],
    "os_versions": ">=7.5.0",
    "collections": [
        {
            "id": "optics_inventory",
            "name": "Transceiver Inventory",
            "type": "cli",
            "priority": "required",
            "cli": {
                "command": "show inventory | include transceiver|Optics",
                "parser_ref": "PARSE_INVENTORY_OPTICS",
                "timeout": 30
            },
            "output": {"format": "text", "store_as": "optics_inventory"}
        },
        {
            "id": "optics_dom_all",
            "name": "DOM Values - All Interfaces",
            "type": "cli",
            "priority": "required",
            "cli": {
                "command": "show controllers optics {{ interface }}",
                "parser_ref": "PARSE_OPTICS_CONTROLLER",
                "timeout": 60
            },
            "output": {"format": "text", "store_as": "optics_dom"}
        },
        {
            "id": "interface_counters",
            "name": "Interface Error Counters",
            "type": "cli",
            "priority": "required",
            "cli": {
                "command": "show interfaces {{ interface }} | include errors|CRC|drops",
                "parser_ref": "PARSE_INTERFACE_ERRORS",
                "timeout": 30
            },
            "output": {"format": "text", "store_as": "interface_errors"}
        },
        {
            "id": "optics_phy_details",
            "name": "Physical Layer Details",
            "type": "cli",
            "priority": "recommended",
            "cli": {
                "command": "show controllers {{ interface }} phy",
                "parser_ref": "PARSE_PHY_DETAILS",
                "timeout": 45
            },
            "output": {"format": "text", "store_as": "phy_details"}
        },
        {
            "id": "gnmi_optics_state",
            "name": "OpenConfig Optics State",
            "type": "gnmi_get",
            "priority": "recommended",
            "gnmi": {
                "path": "/components/component[name={{ interface }}]/optical-channel/state",
                "origin": "openconfig",
                "encoding": "json_ietf"
            },
            "output": {"format": "json", "store_as": "oc_optics_state"}
        },
        {
            "id": "gnmi_interface_counters",
            "name": "OpenConfig Interface Counters",
            "type": "gnmi_get",
            "priority": "recommended",
            "gnmi": {
                "path": "/interfaces/interface[name={{ interface }}]/state/counters",
                "origin": "openconfig",
                "encoding": "json_ietf"
            },
            "output": {"format": "json", "store_as": "oc_interface_counters"}
        },
        {
            "id": "gnmi_optics_stream",
            "name": "Streaming DOM Telemetry",
            "type": "gnmi_subscribe",
            "priority": "optional",
            "gnmi": {
                "path": "/components/component[name={{ interface }}]/optical-channel/state",
                "origin": "openconfig",
                "encoding": "json_ietf",
                "mode": "subscribe_stream",
                "sample_interval": 10000
            },
            "output": {"format": "json", "store_as": "optics_stream"}
        }
    ],
    "tags": ["optics", "transceiver", "dom", "physical-layer", "interface"],
    "created_by": "CX Health Intelligence Team",
    "created_date": "2026-01-15"
}

# S1-CLI Collection for Cisco 8000 SONiC - Script-based wrapper
S1_CLI_COLLECTION = {
    "collection_id": "2000002",
    "name": "S1_CLI_ASIC_HEALTH",
    "version": "1.0.0",
    "description": """SiliconOne ASIC health data collection for Cisco 8000 running SONiC.
Uses a Python wrapper script to execute s1-cli commands and parse the output
into structured JSON format. Collects NPU utilization, memory status, thermal data,
and forwarding metrics.""",
    "category": "hardware",
    "component": "ASIC",
    "product_ids": ["8201-SYS", "8202-SYS"],
    "os_types": ["SONiC"],
    "os_versions": ">=202311",
    "collections": [
        {
            "id": "s1_health_wrapper",
            "name": "S1-CLI Health Wrapper Script",
            "type": "script",
            "priority": "required",
            "script": {
                "language": "python",
                "interpreter": "/usr/bin/python3",
                "source": '''#!/usr/bin/env python3
"""
Simple S1-CLI wrapper for collecting ASIC health data
Platform: Cisco 8000 running SONiC
"""

import json
import subprocess
from datetime import datetime

def execute_s1_command(command):
    """Execute S1-CLI command and return output"""
    result = subprocess.run(
        f"s1-cli {command}",
        shell=True,
        capture_output=True,
        text=True
    )
    return result.stdout

def collect_health_data(device_id):
    """Collect key health metrics from SiliconOne ASIC"""
    
    # Collect NPU utilization
    npu_output = execute_s1_command("show npu utilization")
    
    # Collect memory status
    memory_output = execute_s1_command("show memory status")
    
    # Collect thermal status
    thermal_output = execute_s1_command("show thermal status")
    
    # Parse and structure output
    health_data = {
        "device_id": device_id,
        "timestamp": datetime.utcnow().isoformat() + "Z",
        "metrics": {
            "npu_cpu_percent": parse_npu_cpu(npu_output),
            "tcam_utilization": parse_tcam(memory_output),
            "asic_temperature": parse_thermal(thermal_output)
        },
        "raw_outputs": {
            "npu": npu_output,
            "memory": memory_output,
            "thermal": thermal_output
        }
    }
    
    return health_data

def parse_npu_cpu(output):
    """Parse NPU CPU percentage from output"""
    # Parsing logic for NPU utilization
    return 45.2  # Placeholder

def parse_tcam(output):
    """Parse TCAM utilization from output"""
    # Parsing logic for TCAM
    return 87.3  # Placeholder

def parse_thermal(output):
    """Parse ASIC temperature from output"""
    # Parsing logic for thermal
    return 72.5  # Placeholder

if __name__ == "__main__":
    import sys
    device_id = sys.argv[1] if len(sys.argv) > 1 else "cisco-8201-spine1"
    data = collect_health_data(device_id)
    print(json.dumps(data, indent=2))
''',
                "args": ["{{ device_id }}"],
                "timeout": 60
            },
            "output": {"format": "json", "store_as": "s1_health_metrics"}
        },
        {
            "id": "s1_commands_config",
            "name": "S1-CLI Commands Configuration",
            "type": "config",
            "priority": "required",
            "config": {
                "platform": "cisco_8000",
                "os": "sonic",
                "commands": {
                    "asic_health": [
                        "s1-cli show npu utilization",
                        "s1-cli show memory status",
                        "s1-cli show thermal status"
                    ],
                    "interface_health": [
                        "s1-cli show serdes status",
                        "s1-cli show optics status"
                    ],
                    "forwarding": [
                        "s1-cli show npu counters",
                        "s1-cli show forwarding status"
                    ]
                },
                "collection_schedule": {
                    "frequency": "every_5_minutes",
                    "storage": "azure_blob://customer-storage/odis-data/"
                }
            },
            "output": {"format": "yaml", "store_as": "s1_commands_config"}
        }
    ],
    "tags": ["s1-cli", "silicon-one", "asic", "sonic", "npu", "script"],
    "created_by": "CX Health Intelligence Team",
    "created_date": "2026-01-28"
}

# Diagnostic Data Parser - Optics Controller
OPTICS_PARSER = {
    "parser_id": "3000001",
    "name": "PARSE_OPTICS_CONTROLLER",
    "version": "1.1.0",
    "description": """Parses output from 'show controllers optics' command on IOS-XR devices.
Extracts DOM (Digital Optical Monitoring) values including TX/RX power,
laser bias current, temperature, and voltage readings with alarm thresholds.""",
    "input_type": "cli_output",
    "source_format": "text",
    "os_types": ["IOS-XR"],
    "os_versions": ">=7.0.0",
    "parser": {
        "type": "regex",
        "regex": {
            "patterns": [
                {"name": "interface_name", "pattern": "Controller State:\\s+(?P<interface_name>\\S+)", "type": "string", "required": True},
                {"name": "laser_state", "pattern": "Laser State:\\s+(?P<laser_state>\\w+)", "type": "string", "required": True},
                {"name": "tx_power_dbm", "pattern": "Transmit Power\\s+=\\s+(?P<tx_power_dbm>[-\\d.]+)\\s+dBm", "type": "float", "required": True},
                {"name": "rx_power_dbm", "pattern": "Receive Power\\s+=\\s+(?P<rx_power_dbm>[-\\d.]+)\\s+dBm", "type": "float", "required": True},
                {"name": "laser_bias_ma", "pattern": "Laser Bias Current\\s+=\\s+(?P<laser_bias_ma>[\\d.]+)\\s+mA", "type": "float", "required": False},
                {"name": "temperature_c", "pattern": "Module Temperature\\s+=\\s+(?P<temperature_c>[\\d.]+)\\s+Celsius", "type": "float", "required": False},
                {"name": "voltage_v", "pattern": "Module Voltage\\s+=\\s+(?P<voltage_v>[\\d.]+)\\s+V", "type": "float", "required": False},
                {"name": "tx_power_high_alarm", "pattern": "Tx Power High Alarm\\s+=\\s+(?P<tx_power_high_alarm>[-\\d.]+)", "type": "float", "required": False},
                {"name": "tx_power_low_alarm", "pattern": "Tx Power Low Alarm\\s+=\\s+(?P<tx_power_low_alarm>[-\\d.]+)", "type": "float", "required": False},
                {"name": "rx_power_high_alarm", "pattern": "Rx Power High Alarm\\s+=\\s+(?P<rx_power_high_alarm>[-\\d.]+)", "type": "float", "required": False},
                {"name": "rx_power_low_alarm", "pattern": "Rx Power Low Alarm\\s+=\\s+(?P<rx_power_low_alarm>[-\\d.]+)", "type": "float", "required": False},
                {"name": "lane_data", "pattern": "Lane\\s+(?P<lane_id>\\d+).*?TX Power\\s+(?P<lane_tx_power>[-\\d.]+).*?RX Power\\s+(?P<lane_rx_power>[-\\d.]+)", "type": "list", "required": False}
            ]
        }
    },
    "output_schema": [
        {"name": "interface_name", "type": "string", "description": "Controller/interface name"},
        {"name": "laser_state", "type": "string", "description": "Current laser state (On, Off, Unknown)"},
        {"name": "tx_power_dbm", "type": "float", "description": "Transmit optical power", "unit": "dBm"},
        {"name": "rx_power_dbm", "type": "float", "description": "Receive optical power", "unit": "dBm"},
        {"name": "laser_bias_ma", "type": "float", "description": "Laser bias current", "unit": "mA"},
        {"name": "temperature_c", "type": "float", "description": "Module temperature", "unit": "Celsius"},
        {"name": "voltage_v", "type": "float", "description": "Module supply voltage", "unit": "V"},
        {"name": "thresholds", "type": "object", "description": "DOM alarm thresholds (high/low for TX/RX power)"},
        {"name": "lanes", "type": "list", "description": "Per-lane DOM values for multi-lane optics"}
    ],
    "validation": {
        "required_fields": ["interface_name", "laser_state", "tx_power_dbm", "rx_power_dbm"],
        "type_checks": True
    },
    "tags": ["optics", "dom", "parser", "ios-xr"],
    "created_by": "CX Health Intelligence Team",
    "created_date": "2026-01-15"
}

# S1-CLI Parser - Parses JSON output from the wrapper script
S1_NPU_PARSER = {
    "parser_id": "3000002",
    "name": "PARSE_S1_HEALTH_JSON",
    "version": "1.0.0",
    "description": """Parses the JSON output from the S1-CLI health wrapper script.
The wrapper script executes multiple s1-cli commands and returns structured JSON
containing NPU metrics, TCAM utilization, and thermal data.""",
    "input_type": "script_output",
    "source_format": "json",
    "os_types": ["SONiC"],
    "os_versions": ">=202311",
    "parser": {
        "type": "jmespath",
        "jmespath": {
            "expressions": [
                {"name": "device_id", "path": "device_id", "type": "string", "required": True},
                {"name": "timestamp", "path": "timestamp", "type": "string", "required": True},
                {"name": "npu_cpu_percent", "path": "metrics.npu_cpu_percent", "type": "float", "required": True},
                {"name": "tcam_utilization", "path": "metrics.tcam_utilization", "type": "float", "required": True},
                {"name": "asic_temperature", "path": "metrics.asic_temperature", "type": "float", "required": True}
            ]
        },
        "sample_input": '''{
  "device_id": "cisco-8201-spine1",
  "timestamp": "2026-01-29T18:45:32Z",
  "metrics": {
    "npu_cpu_percent": 45.2,
    "tcam_utilization": 87.3,
    "asic_temperature": 72.5
  }
}''',
        "sample_output": {
            "device_id": "cisco-8201-spine1",
            "timestamp": "2026-01-29T18:45:32Z",
            "npu_cpu_percent": 45.2,
            "tcam_utilization": 87.3,
            "asic_temperature": 72.5
        }
    },
    "output_schema": [
        {"name": "device_id", "type": "string", "description": "Device identifier"},
        {"name": "timestamp", "type": "string", "description": "Collection timestamp (ISO 8601)"},
        {"name": "npu_cpu_percent", "type": "float", "description": "NPU CPU utilization", "unit": "%"},
        {"name": "tcam_utilization", "type": "float", "description": "TCAM memory utilization", "unit": "%"},
        {"name": "asic_temperature", "type": "float", "description": "ASIC junction temperature", "unit": "Celsius"}
    ],
    "validation": {
        "required_fields": ["device_id", "npu_cpu_percent", "tcam_utilization", "asic_temperature"],
        "type_checks": True
    },
    "tags": ["s1-cli", "npu", "sonic", "parser", "json", "jmespath"],
    "created_by": "CX Health Intelligence Team",
    "created_date": "2026-01-28"
}

# Health Check Rule - Optics DOM
OPTICS_HEALTH_RULE = {
    "rule_id": "4000001",
    "name": "OPTICS_DOM_HEALTH_CHECK",
    "version": "1.3.0",
    "description": """Health check rules for optical transceiver DOM (Digital Optical Monitoring) values.
Validates TX/RX power levels, temperature, voltage, and bias current against
manufacturer thresholds and operational baselines.""",
    "category": "hardware",
    "component": "OPTICS",
    "severity": "MAJOR",
    "product_ids": ["8201-SYS", "8202-SYS", "8808-SYS", "NCS-55A1-36H-SE-S"],
    "os_types": ["IOS-XR"],
    "os_versions": ">=7.5.0",
    "requires": {
        "collection_lists": ["OPTICS_TRANSCEIVER_DIAGNOSTICS"],
        "parsers": ["PARSE_OPTICS_CONTROLLER"]
    },
    "conditions": [
        {
            "id": "rx_power_low_critical",
            "name": "RX Power Below Critical Threshold",
            "description": "Checks if receive optical power has dropped below the manufacturer's low alarm threshold, indicating potential fiber issues, connector problems, or remote transmitter failure.",
            "eval": {
                "type": "threshold",
                "threshold": {"field": "rx_power_dbm", "operator": "lt", "value": -25.0, "unit": "dBm"}
            },
            "result": {"healthy": "RX power is within acceptable range", "unhealthy": "RX power is critically low (< -25.0 dBm)"}
        },
        {
            "id": "rx_power_low_warning",
            "name": "RX Power Below Warning Threshold",
            "description": "Checks if receive optical power is approaching the low alarm threshold. Early warning for degrading optical path.",
            "eval": {
                "type": "range",
                "range": {"field": "rx_power_dbm", "min": -25.0, "max": -20.0, "unit": "dBm"}
            },
            "result": {"healthy": "RX power is above warning threshold", "unhealthy": "RX power is in warning range (-25.0 to -20.0 dBm)"}
        },
        {
            "id": "rx_power_high_critical",
            "name": "RX Power Above Critical Threshold",
            "description": "Checks if receive optical power exceeds the high alarm threshold. Over-power condition may damage receiver components.",
            "eval": {
                "type": "threshold",
                "threshold": {"field": "rx_power_dbm", "operator": "gt", "value": 3.0, "unit": "dBm"}
            },
            "result": {"healthy": "RX power is not over-threshold", "unhealthy": "RX power is critically high (> 3.0 dBm) - receiver damage risk"}
        },
        {
            "id": "tx_power_low_critical",
            "name": "TX Power Below Critical Threshold",
            "description": "Checks if transmit optical power has dropped below acceptable levels. May indicate laser degradation or power supply issues.",
            "eval": {
                "type": "threshold",
                "threshold": {"field": "tx_power_dbm", "operator": "lt", "value": -10.0, "unit": "dBm"}
            },
            "result": {"healthy": "TX power is within acceptable range", "unhealthy": "TX power is critically low (< -10.0 dBm)"}
        },
        {
            "id": "laser_state_off",
            "name": "Laser State Unexpected Off",
            "description": "Verifies the laser is in expected state. Unexpected 'Off' state on an active interface indicates a fault condition.",
            "eval": {
                "type": "pattern",
                "pattern": {"field": "laser_state", "regex": "^Off$", "match": False}
            },
            "result": {"healthy": "Laser is in 'On' state", "unhealthy": "Laser is unexpectedly 'Off' on active interface"}
        },
        {
            "id": "temperature_high_critical",
            "name": "Module Temperature Critical",
            "description": "Checks if transceiver module temperature exceeds safe operating range. High temperature accelerates component degradation.",
            "eval": {
                "type": "threshold",
                "threshold": {"field": "temperature_c", "operator": "gt", "value": 75.0, "unit": "Celsius"}
            },
            "result": {"healthy": "Module temperature is within safe range", "unhealthy": "Module temperature is critically high (> 75°C)"}
        },
        {
            "id": "temperature_high_warning",
            "name": "Module Temperature Warning",
            "description": "Early warning for elevated module temperature.",
            "eval": {
                "type": "range",
                "range": {"field": "temperature_c", "min": 65.0, "max": 75.0, "unit": "Celsius"}
            },
            "result": {"healthy": "Module temperature is below warning level", "unhealthy": "Module temperature is elevated (65-75°C) - monitor closely"}
        },
        {
            "id": "rx_power_degrading",
            "name": "RX Power Degradation Trend",
            "description": "Detects gradual RX power degradation over time, indicating potential fiber aging or connector contamination.",
            "eval": {
                "type": "trend",
                "trend": {"field": "rx_power_dbm", "window": "7d", "direction": "decreasing", "rate": 0.5}
            },
            "result": {"healthy": "RX power is stable over the past 7 days", "unhealthy": "RX power is degrading (> 0.5 dB loss in 7 days)"}
        },
        {
            "id": "lane_power_imbalance",
            "name": "Multi-Lane Power Imbalance",
            "description": "Checks for significant power variation between lanes in multi-lane transceivers (QSFP28, QSFP-DD).",
            "eval": {
                "type": "expression",
                "expression": {"formula": "max(lanes.tx_power) - min(lanes.tx_power) > 3.0", "variables": ["lanes"]}
            },
            "result": {"healthy": "Lane power is balanced (< 3 dB variance)", "unhealthy": "Significant power imbalance between lanes (> 3 dB)"}
        }
    ],
    "actions": [
        {
            "trigger": "rx_power_low_critical",
            "type": "alert",
            "priority": "immediate",
            "alert": {"severity": "CRITICAL", "message": "Critical RX power loss detected on {{ interface_name }}. Current: {{ rx_power_dbm }} dBm. Immediate attention required."}
        },
        {
            "trigger": "rx_power_low_critical",
            "type": "collect_more",
            "priority": "immediate",
            "collect_more": {"collection_list_ref": "OPTICS_EXTENDED_DIAGNOSTICS"}
        },
        {
            "trigger": "rx_power_low_critical",
            "type": "escalate",
            "priority": "immediate",
            "escalate": {"type": "tac_case", "message": "Optical interface {{ interface_name }} has lost RX signal. Collected diagnostics attached."}
        },
        {
            "trigger": "laser_state_off",
            "type": "alert",
            "priority": "immediate",
            "alert": {"severity": "MAJOR", "message": "Laser unexpectedly off on {{ interface_name }}."}
        },
        {
            "trigger": "laser_state_off",
            "type": "remediate",
            "priority": "scheduled",
            "remediate": {"workflow_ref": "OPTICS_LASER_RECOVERY_WORKFLOW"}
        },
        {
            "trigger": "temperature_high_critical",
            "type": "alert",
            "priority": "immediate",
            "alert": {"severity": "CRITICAL", "message": "Transceiver on {{ interface_name }} is overheating. Temperature: {{ temperature_c }}°C."}
        },
        {
            "trigger": "temperature_high_critical",
            "type": "escalate",
            "priority": "immediate",
            "escalate": {"type": "engineering", "message": "Investigate environmental conditions and airflow for {{ interface_name }}."}
        },
        {
            "trigger": "rx_power_degrading",
            "type": "alert",
            "priority": "scheduled",
            "alert": {"severity": "WARNING", "message": "Gradual RX power degradation detected on {{ interface_name }}. Consider fiber inspection."}
        },
        {
            "trigger": "lane_power_imbalance",
            "type": "escalate",
            "priority": "scheduled",
            "escalate": {"type": "rma", "message": "Multi-lane transceiver {{ interface_name }} showing lane imbalance. RMA recommended."}
        }
    ],
    "tags": ["optics", "dom", "transceiver", "health-check", "physical-layer"],
    "knowledge_refs": [
        "https://www.cisco.com/c/en/us/support/docs/optical/dwdm/...",
        "FN-12345: Transceiver DOM Monitoring Best Practices"
    ],
    "created_by": "CX Health Intelligence Team",
    "created_date": "2026-01-15"
}

# S1 ASIC Health Rule
S1_ASIC_HEALTH_RULE = {
    "rule_id": "4000002",
    "name": "S1_ASIC_HEALTH_CHECK",
    "version": "1.0.0",
    "description": """Health check rules for SiliconOne ASIC on Cisco 8000 SONiC.
Validates NPU utilization, TCAM usage, and thermal conditions.""",
    "category": "hardware",
    "component": "ASIC",
    "severity": "MAJOR",
    "product_ids": ["8201-SYS", "8202-SYS"],
    "os_types": ["SONiC"],
    "os_versions": ">=202311",
    "requires": {
        "collection_lists": ["S1_CLI_ASIC_HEALTH"],
        "parsers": ["PARSE_S1_HEALTH_JSON"]
    },
    "conditions": [
        {
            "id": "npu_cpu_high",
            "name": "NPU CPU High Utilization",
            "description": "Checks if NPU CPU utilization exceeds safe operating threshold.",
            "eval": {
                "type": "threshold",
                "threshold": {"field": "npu_cpu_percent", "operator": "gt", "value": 85.0, "unit": "%"}
            },
            "result": {"healthy": "NPU CPU utilization is within acceptable range", "unhealthy": "NPU CPU utilization is high (> 85%)"}
        },
        {
            "id": "tcam_utilization_high",
            "name": "TCAM Utilization High",
            "description": "Checks if TCAM utilization is approaching capacity limits.",
            "eval": {
                "type": "threshold",
                "threshold": {"field": "tcam_utilization", "operator": "gt", "value": 90.0, "unit": "%"}
            },
            "result": {"healthy": "TCAM utilization is within acceptable range", "unhealthy": "TCAM utilization is critically high (> 90%)"}
        },
        {
            "id": "asic_temperature_high",
            "name": "ASIC Temperature High",
            "description": "Checks if ASIC temperature exceeds thermal threshold.",
            "eval": {
                "type": "threshold",
                "threshold": {"field": "asic_temperature", "operator": "gt", "value": 85.0, "unit": "Celsius"}
            },
            "result": {"healthy": "ASIC temperature is within safe range", "unhealthy": "ASIC temperature is high (> 85°C)"}
        }
    ],
    "actions": [
        {
            "trigger": "npu_cpu_high",
            "type": "alert",
            "priority": "immediate",
            "alert": {"severity": "MAJOR", "message": "High NPU CPU utilization detected: {{ npu_cpu_percent }}%"}
        },
        {
            "trigger": "tcam_utilization_high",
            "type": "alert",
            "priority": "immediate",
            "alert": {"severity": "CRITICAL", "message": "TCAM near capacity: {{ tcam_utilization }}%. Route scale may be impacted."}
        },
        {
            "trigger": "asic_temperature_high",
            "type": "escalate",
            "priority": "immediate",
            "escalate": {"type": "engineering", "message": "ASIC overheating. Check airflow and cooling systems."}
        }
    ],
    "tags": ["s1-cli", "silicon-one", "asic", "health-check", "sonic"],
    "knowledge_refs": [],
    "created_by": "CX Health Intelligence Team",
    "created_date": "2026-01-28"
}


# Health Playbooks - Wrap collections, parsers, and rules into deployable packages
OPTICS_PLAYBOOK = {
    "playbook_id": "PB-OPTICS-001",
    "name": "Optics Health Monitoring Playbook",
    "version": "1.0.0",
    "description": """Complete optics health monitoring playbook for Cisco IOS-XR routers.
This playbook combines transceiver diagnostic data collection, DOM value parsing,
and comprehensive health check rules to provide proactive monitoring of optical
interfaces.

Deployment Flow:
1. Collect transceiver inventory and DOM values via CLI and gNMI
2. Parse collected data using regex patterns to extract key metrics
3. Evaluate health rules for threshold violations and anomalies
4. Trigger alerts and remediation actions as configured

Recommended for: Core routers, spine switches, and any devices with optical interfaces.""",
    "category": "hardware",
    "component": "OPTICS",
    "product_ids": ["8201-SYS", "8202-SYS", "8808-SYS", "NCS-55A1-36H-SE-S"],
    "os_types": ["IOS-XR"],
    "os_versions": ">=7.5.0",
    "collection_refs": ["OPTICS_TRANSCEIVER_DIAGNOSTICS"],
    "parser_refs": ["PARSE_OPTICS_CONTROLLER"],
    "rule_refs": ["OPTICS_DOM_HEALTH_CHECK"],
    "execution": {
        "schedule": "every_5_minutes",
        "timeout_seconds": 300,
        "parallel_execution": True,
        "retry_policy": {
            "max_retries": 3,
            "retry_delay_seconds": 30
        }
    },
    "deployment": {
        "target_groups": ["core-routers", "spine-switches"],
        "rollout_strategy": "canary",
        "storage": "azure_blob://customer-storage/odis-data/optics/",
        "notifications": {
            "channels": ["teams", "pagerduty"],
            "severity_threshold": "MAJOR"
        }
    },
    "tags": ["optics", "dom", "health", "monitoring", "proactive"],
    "knowledge_refs": ["https://wiki.example.com/optics-health-guide"],
    "created_by": "CX Health Intelligence Team",
    "created_date": "2026-01-29"
}

S1_ASIC_PLAYBOOK = {
    "playbook_id": "PB-S1-ASIC-001",
    "name": "S1 ASIC Health Monitoring Playbook",
    "version": "1.0.0",
    "description": """SiliconOne ASIC health monitoring playbook for Cisco 8000 SONiC devices.
This playbook uses the S1-CLI Python wrapper to collect ASIC health metrics,
parses the JSON output using JMESPath expressions, and evaluates health rules
for NPU, TCAM, and thermal conditions.

Deployment Flow:
1. Execute S1-CLI wrapper script to collect NPU/memory/thermal data
2. Parse JSON output using JMESPath expressions
3. Evaluate health rules for ASIC resource and thermal conditions
4. Trigger alerts and additional diagnostics as needed

Recommended for: Cisco 8000 series routers running SONiC operating system.""",
    "category": "hardware",
    "component": "ASIC",
    "product_ids": ["8201-SYS", "8202-SYS"],
    "os_types": ["SONiC"],
    "os_versions": ">=202311",
    "collection_refs": ["S1_CLI_ASIC_HEALTH"],
    "parser_refs": ["PARSE_S1_HEALTH_JSON"],
    "rule_refs": ["S1_ASIC_HEALTH_CHECK"],
    "execution": {
        "schedule": "every_5_minutes",
        "timeout_seconds": 120,
        "parallel_execution": False,
        "retry_policy": {
            "max_retries": 2,
            "retry_delay_seconds": 15
        }
    },
    "deployment": {
        "target_groups": ["sonic-devices", "cisco-8000"],
        "rollout_strategy": "immediate",
        "storage": "azure_blob://customer-storage/odis-data/asic/",
        "notifications": {
            "channels": ["teams"],
            "severity_threshold": "MAJOR"
        }
    },
    "tags": ["s1-cli", "asic", "silicon-one", "sonic", "npu", "health"],
    "knowledge_refs": ["https://wiki.example.com/s1-asic-health-guide"],
    "created_by": "CX Health Intelligence Team",
    "created_date": "2026-01-29"
}


async def clear_existing_data():
    """Clear existing health intelligence data."""
    async with httpx.AsyncClient(timeout=30.0) as client:
        # Clear playbooks first (depends on others)
        try:
            res = await client.get(f"{BASE_URL}/health-playbooks/")
            if res.status_code == 200:
                for item in res.json().get("items", []):
                    await client.delete(f"{BASE_URL}/health-playbooks/{item['id']}")
            print("  Cleared health playbooks")
        except Exception as e:
            print(f"  Could not clear health playbooks: {e}")
        
        # Clear diagnostic collections
        try:
            res = await client.get(f"{BASE_URL}/diagnostic-collections/")
            if res.status_code == 200:
                for item in res.json().get("items", []):
                    await client.delete(f"{BASE_URL}/diagnostic-collections/{item['id']}")
            print("  Cleared diagnostic collections")
        except Exception as e:
            print(f"  Could not clear diagnostic collections: {e}")
        
        # Clear diagnostic parsers
        try:
            res = await client.get(f"{BASE_URL}/diagnostic-parsers/")
            if res.status_code == 200:
                for item in res.json().get("items", []):
                    await client.delete(f"{BASE_URL}/diagnostic-parsers/{item['id']}")
            print("  Cleared diagnostic parsers")
        except Exception as e:
            print(f"  Could not clear diagnostic parsers: {e}")
        
        # Clear health check rules
        try:
            res = await client.get(f"{BASE_URL}/health-check-rules/")
            if res.status_code == 200:
                for item in res.json().get("items", []):
                    await client.delete(f"{BASE_URL}/health-check-rules/{item['id']}")
            print("  Cleared health check rules")
        except Exception as e:
            print(f"  Could not clear health check rules: {e}")


async def seed_data():
    """Seed health intelligence demo data."""
    print("\n" + "="*70)
    print("Health Intelligence Demo Data Seeder")
    print("="*70 + "\n")
    
    print("Clearing existing data...")
    await clear_existing_data()
    print()
    
    async with httpx.AsyncClient(timeout=30.0) as client:
        # Create Diagnostic Collections
        print("[1/3] Creating Diagnostic Collection Lists...")
        for collection in [OPTICS_COLLECTION, S1_CLI_COLLECTION]:
            try:
                res = await client.post(f"{BASE_URL}/diagnostic-collections/", json=collection)
                if res.status_code == 201:
                    data = res.json()
                    cli_count = len([c for c in collection['collections'] if c['type'] == 'cli'])
                    gnmi_count = len([c for c in collection['collections'] if c['type'].startswith('gnmi')])
                    print(f"  [OK] {collection['name']}")
                    print(f"       {cli_count} CLI + {gnmi_count} gNMI collections | {collection['component']}")
                else:
                    print(f"  [FAIL] {collection['name']} - {res.status_code}: {res.text[:100]}")
            except Exception as e:
                print(f"  [ERROR] {collection['name']}: {e}")
        print()
        
        # Create Diagnostic Parsers
        print("[2/3] Creating Diagnostic Data Parsers...")
        for parser in [OPTICS_PARSER, S1_NPU_PARSER]:
            try:
                res = await client.post(f"{BASE_URL}/diagnostic-parsers/", json=parser)
                if res.status_code == 201:
                    pattern_count = len(parser['parser'].get('regex', {}).get('patterns', []))
                    print(f"  [OK] {parser['name']}")
                    print(f"       {pattern_count} regex patterns | {parser['input_type']}")
                else:
                    print(f"  [FAIL] {parser['name']} - {res.status_code}: {res.text[:100]}")
            except Exception as e:
                print(f"  [ERROR] {parser['name']}: {e}")
        print()
        
        # Create Health Check Rules
        print("[3/4] Creating Health Check Rules...")
        for rule in [OPTICS_HEALTH_RULE, S1_ASIC_HEALTH_RULE]:
            try:
                res = await client.post(f"{BASE_URL}/health-check-rules/", json=rule)
                if res.status_code == 201:
                    cond_count = len(rule['conditions'])
                    action_count = len(rule['actions'])
                    print(f"  [OK] {rule['name']}")
                    print(f"       {cond_count} conditions | {action_count} actions | {rule['severity']}")
                else:
                    print(f"  [FAIL] {rule['name']} - {res.status_code}: {res.text[:100]}")
            except Exception as e:
                print(f"  [ERROR] {rule['name']}: {e}")
        print()
        
        # Create Health Playbooks
        print("[4/4] Creating Health Playbooks...")
        for playbook in [OPTICS_PLAYBOOK, S1_ASIC_PLAYBOOK]:
            try:
                res = await client.post(f"{BASE_URL}/health-playbooks/", json=playbook)
                if res.status_code == 201:
                    coll_count = len(playbook['collection_refs'])
                    parser_count = len(playbook['parser_refs'])
                    rule_count = len(playbook['rule_refs'])
                    print(f"  [OK] {playbook['name']}")
                    print(f"       {coll_count} collections | {parser_count} parsers | {rule_count} rules")
                else:
                    print(f"  [FAIL] {playbook['name']} - {res.status_code}: {res.text[:100]}")
            except Exception as e:
                print(f"  [ERROR] {playbook['name']}: {e}")
    
    print("\n" + "="*70)
    print("Health Intelligence Demo Data Complete!")
    print("="*70)
    print("""
Components Created:
  - Diagnostic Collection Lists: 2 (Optics, S1-CLI)
  - Diagnostic Parsers: 2 (Optics Controller, S1 NPU)
  - Health Check Rules: 2 (Optics DOM, S1 ASIC)
  - Health Playbooks: 2 (Optics Monitoring, S1 ASIC Monitoring)

Features Demonstrated:
  - CLI-based and gNMI-based data collection
  - Script-based collection with Python wrappers
  - Regex and JMESPath parsing
  - Multiple condition types (threshold, range, pattern, trend, expression)
  - Automated actions (alerts, escalation, remediation)
  - Deployable playbooks with execution and deployment configs
""")
    print("="*70 + "\n")


if __name__ == "__main__":
    asyncio.run(seed_data())
