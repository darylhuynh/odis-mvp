"""IETF/NMOP compliant seed data for ODIS MVP.

Aligned with fault-intelligence-data-models specification:
- Fault Signature: Section 5 (ietf-fault-signature YANG module)
- Repair Workflow: Section 6 (ietf-repair-action-workflow YANG module)
"""
import asyncio
import httpx

BASE_URL = "http://localhost:8000/api/v1"

# ============================================================================
# FAULT SIGNATURES - IETF Compliant (Section 5)
# ============================================================================
FAULT_SIGNATURES = [
    {
        "name": "FAN_TRAY_THERMAL_FAULT",
        "severity": "CRITICAL",
        "priority": 1,
        "symptom": "EQUIPMENT_FAILURE",
        "description": "A thermal or voltage fault has occurred on a fan tray module. This fault is triggered when the system detects low voltage alarms or invalid sensor read errors on fan tray components.",
        "product_ids": ["8808-SYS", "8818-SYS"],
        "os_versions": ["IOS XR 7.5.1", "IOS XR 7.6.*", "IOS XR 7.7.*", "IOS XR 7.8.*", "IOS XR 7.9.*", "IOS XR 7.10.*", "IOS XR 7.11.*", "IOS XR 24.*"],
        "component": "FAN",
        "tags": ["thermal", "voltage", "fan-tray", "hardware"],
        "conditions": {
            "logic": "1 OR 2",
            "logic_lookback_time": 120,
            "events": [
                {
                    "id": 1,
                    "type": "syslog",
                    "path": "syslog",
                    "message_type": "PKT_INFRA-FM-2-FAULT_CRITICAL",
                    "message_sample": "envmon[156]: %PKT_INFRA-FM-2-FAULT_CRITICAL : ALARM_CRITICAL :low voltage alarm :DECLARE :0/FT0: Input_Vol",
                    "evaluation": {
                        "type": "regex",
                        "value": "PKT_INFRA-FM-2-FAULT_CRITICAL.*voltage alarm.*DECLARE.*\\d+/FT(\\d+).*Input",
                        "parameters": [
                            {
                                "type": "extract_to_variable",
                                "name": "fan_tray_id",
                                "source": "match.group(1)",
                                "description": "Fan tray module number extracted from syslog message"
                            }
                        ]
                    },
                    "match_count": 1,
                    "match_period": 0,
                    "clear_event": {
                        "pattern": "PKT_INFRA-FM-2-FAULT_CRITICAL.*voltage alarm.*CLEAR.*\\d+/FT(\\d+)",
                        "lookback_period": 1200
                    }
                },
                {
                    "id": 2,
                    "type": "syslog",
                    "path": "syslog",
                    "message_type": "PKT_INFRA-FM-4-FAULT_MINOR",
                    "message_sample": "envmon[156]: %PKT_INFRA-FM-4-FAULT_MINOR : ALARM_MINOR :Invalid sensor :DECLARE :0/FT1: Invalid Sensor",
                    "evaluation": {
                        "type": "regex",
                        "value": "PKT_INFRA-FM-4-FAULT_MINOR.*Invalid sensor.*DECLARE.*\\d+/FT(\\d+)",
                        "parameters": [
                            {
                                "type": "extract_to_variable",
                                "name": "fan_tray_id",
                                "source": "match.group(1)",
                                "description": "Fan tray module number"
                            }
                        ]
                    },
                    "match_count": 1,
                    "match_period": 0,
                    "clear_event": {
                        "pattern": "PKT_INFRA-FM-4-FAULT_MINOR.*CLEAR.*\\d+/FT(\\d+)",
                        "lookback_period": 1200
                    }
                }
            ]
        }
    },
    {
        "name": "PSU_VOLTAGE_FAULT",
        "severity": "CRITICAL",
        "priority": 1,
        "symptom": "POWER_PROBLEM",
        "description": "Power Supply Unit voltage is outside acceptable operating range. This indicates a failing or degraded PSU that requires immediate attention to prevent system shutdown.",
        "product_ids": ["8808-SYS", "8818-SYS", "8804-SYS"],
        "os_versions": ["IOS XR 7.*", "IOS XR 24.*"],
        "component": "PSU",
        "tags": ["power", "voltage", "hardware", "critical"],
        "conditions": {
            "logic": "1",
            "logic_lookback_time": 60,
            "events": [
                {
                    "id": 1,
                    "type": "syslog",
                    "path": "syslog",
                    "message_type": "PKT_INFRA-FM-2-FAULT_CRITICAL",
                    "message_sample": "envmon[156]: %PKT_INFRA-FM-2-FAULT_CRITICAL : PSU1 voltage out of range",
                    "evaluation": {
                        "type": "regex",
                        "value": "PKT_INFRA-FM-2-FAULT_CRITICAL.*PSU(\\d+).*voltage.*out of range",
                        "parameters": [
                            {
                                "type": "extract_to_variable",
                                "name": "psu_id",
                                "source": "match.group(1)",
                                "description": "PSU slot number"
                            }
                        ]
                    },
                    "match_count": 1,
                    "match_period": 0,
                    "clear_event": {
                        "pattern": "PKT_INFRA-FM-2-FAULT_CRITICAL.*PSU(\\d+).*voltage.*CLEAR",
                        "lookback_period": 600
                    }
                }
            ]
        }
    },
    {
        "name": "LINECARD_ASIC_ERROR",
        "severity": "MAJOR",
        "priority": 2,
        "symptom": "ASIC_ERROR",
        "description": "ASIC error detected on linecard. This may indicate hardware degradation or memory errors that could affect forwarding performance.",
        "product_ids": ["8808-SYS", "8818-SYS"],
        "os_versions": ["IOS XR 7.*", "IOS XR 24.*"],
        "component": "LINECARD",
        "tags": ["asic", "hardware", "linecard", "silicon-one"],
        "conditions": {
            "logic": "1",
            "logic_lookback_time": 300,
            "events": [
                {
                    "id": 1,
                    "type": "syslog",
                    "path": "syslog",
                    "message_type": "MEMORY-ECC",
                    "message_sample": "LC/0/1/CPU0: MEMORY: ECC correctable error detected",
                    "evaluation": {
                        "type": "regex",
                        "value": "LC/0/(\\d+)/CPU0.*MEMORY.*ECC.*(correctable|uncorrectable).*error",
                        "parameters": [
                            {
                                "type": "extract_to_variable",
                                "name": "linecard_slot",
                                "source": "match.group(1)",
                                "description": "Linecard slot number"
                            },
                            {
                                "type": "extract_to_variable",
                                "name": "error_type",
                                "source": "match.group(2)",
                                "description": "ECC error type (correctable/uncorrectable)"
                            }
                        ]
                    },
                    "match_count": 3,
                    "match_period": 300
                }
            ]
        }
    },
    {
        "name": "OPTICS_RX_POWER_LOW",
        "severity": "WARNING",
        "priority": 3,
        "symptom": "OPTICS_DEGRADED",
        "description": "Optical transceiver receive power is below acceptable threshold. This may indicate fiber degradation, dirty connectors, or failing optics.",
        "product_ids": ["8808-SYS", "8818-SYS", "NCS-5500"],
        "os_versions": ["IOS XR 7.*", "IOS XR 24.*"],
        "component": "OPTICS",
        "tags": ["optics", "power", "fiber", "transceiver"],
        "conditions": {
            "logic": "1",
            "logic_lookback_time": 60,
            "events": [
                {
                    "id": 1,
                    "type": "syslog",
                    "path": "syslog",
                    "message_type": "OPTICS-2-RX_POWER_LOW",
                    "message_sample": "OPTICS-2-RX_POWER_LOW: HundredGigE0/0/0/1 Rx power -15.8 dBm below threshold",
                    "evaluation": {
                        "type": "regex",
                        "value": "OPTICS-2-RX_POWER_LOW.*(HundredGigE\\d+/\\d+/\\d+/\\d+).*Rx power.*(-?\\d+\\.\\d+).*below",
                        "parameters": [
                            {
                                "type": "extract_to_variable",
                                "name": "interface",
                                "source": "match.group(1)",
                                "description": "Interface name"
                            },
                            {
                                "type": "extract_to_variable",
                                "name": "rx_power_dbm",
                                "source": "match.group(2)",
                                "description": "Receive power in dBm"
                            }
                        ]
                    },
                    "match_count": 1,
                    "match_period": 0,
                    "clear_event": {
                        "pattern": "OPTICS-2-RX_POWER_NORMAL.*(HundredGigE\\d+/\\d+/\\d+/\\d+)",
                        "lookback_period": 3600
                    }
                }
            ]
        }
    },
    {
        "name": "BGP_NEIGHBOR_DOWN",
        "severity": "MAJOR",
        "priority": 2,
        "symptom": "ROUTING_PROTOCOL_DOWN",
        "description": "BGP neighbor session has transitioned to down state. This affects routing convergence and may indicate connectivity or configuration issues.",
        "product_ids": ["8808-SYS", "8818-SYS", "NCS-5500", "ASR-9000"],
        "os_versions": ["IOS XR 7.*", "IOS XR 24.*"],
        "component": "SOFTWARE",
        "tags": ["bgp", "routing", "neighbor", "session"],
        "conditions": {
            "logic": "1",
            "logic_lookback_time": 60,
            "events": [
                {
                    "id": 1,
                    "type": "syslog",
                    "path": "syslog",
                    "message_type": "BGP-5-ADJCHANGE",
                    "message_sample": "BGP-5-ADJCHANGE: neighbor 10.1.1.1 vrf default Down reason: Hold time expired",
                    "evaluation": {
                        "type": "regex",
                        "value": "BGP-5-ADJCHANGE.*neighbor (\\d+\\.\\d+\\.\\d+\\.\\d+).*vrf (\\S+).*Down.*reason: (.*)",
                        "parameters": [
                            {
                                "type": "extract_to_variable",
                                "name": "neighbor_ip",
                                "source": "match.group(1)",
                                "description": "BGP neighbor IP address"
                            },
                            {
                                "type": "extract_to_variable",
                                "name": "vrf_name",
                                "source": "match.group(2)",
                                "description": "VRF name"
                            },
                            {
                                "type": "extract_to_variable",
                                "name": "down_reason",
                                "source": "match.group(3)",
                                "description": "Reason for session down"
                            }
                        ]
                    },
                    "match_count": 1,
                    "match_period": 0,
                    "clear_event": {
                        "pattern": "BGP-5-ADJCHANGE.*neighbor (\\d+\\.\\d+\\.\\d+\\.\\d+).*vrf (\\S+).*Up",
                        "lookback_period": 1800
                    }
                }
            ]
        }
    },
    {
        "name": "INTERFACE_CRC_ERRORS",
        "severity": "WARNING",
        "priority": 4,
        "symptom": "INTERFACE_ERRORS",
        "description": "Interface experiencing elevated CRC errors indicating potential physical layer issues such as cable problems, connector issues, or transceiver degradation.",
        "product_ids": ["8808-SYS", "8818-SYS", "NCS-5500"],
        "os_versions": ["IOS XR 7.*", "IOS XR 24.*"],
        "component": "INTERFACE",
        "tags": ["interface", "crc", "errors", "physical"],
        "conditions": {
            "logic": "1",
            "logic_lookback_time": 60,
            "events": [
                {
                    "id": 1,
                    "type": "telemetry",
                    "path": "Cisco-IOS-XR-infra-statsd-oper:infra-statistics/interfaces/interface/latest/generic-counters",
                    "evaluation": {
                        "type": "threshold",
                        "value": "in-crc-errors",
                        "operator": "gt",
                        "threshold_value": 100.0,
                        "parameters": [
                            {
                                "type": "extract_to_variable",
                                "name": "interface_name",
                                "source": "sensor_path.interface",
                                "description": "Interface name"
                            },
                            {
                                "type": "extract_to_variable",
                                "name": "crc_rate",
                                "source": "value",
                                "description": "CRC error rate per second"
                            }
                        ]
                    },
                    "match_count": 5,
                    "match_period": 60
                }
            ]
        }
    }
]

# ============================================================================
# REPAIR WORKFLOWS - IETF Compliant (Section 6)
# ============================================================================
REPAIR_WORKFLOWS = [
    {
        "signature_id": 1,  # Will be updated after signature creation
        "metadata": {
            "name": "FAN_TRAY_THERMAL_FAULT_REPAIR",
            "description": "Repair action workflow for Fan Tray thermal/voltage fault on Cisco 8000 Series. This workflow validates the Fan Tray status, checks voltage and current readings, and determines if an RMA is required.",
            "version": "1.0.0"
        },
        "inputs": [
            {
                "name": "fan_tray_id",
                "source": "{{ alert_vars.fan_tray_id }}",
                "type": "string",
                "description": "Fan tray module number extracted from the fault signature (e.g., 0, 1)"
            }
        ],
        "action_groups": [],
        "steps": [
            {
                "step_id": "1",
                "name": "identify_faulted_fan_tray",
                "description": "Validate that the target Fan Tray is experiencing issues by checking the environment status for the identified location.",
                "validation": {
                    "eval_cli": {
                        "commands": ["show environment all location 0/FT{{ fan_tray_id }}"],
                        "pattern": "(Input_Vol|Input_Cur|Power Used)[\\s]+[-]",
                        "negate": False,
                        "outputs": [
                            {"name": "has_dash_values", "source": "{{ result.matched }}", "type": "boolean", "description": "True if dash values found indicating sensor failure"}
                        ]
                    }
                },
                "action_select": [
                    {
                        "action_id": "1",
                        "name": "sensor_failure_detected",
                        "description": "Dash values detected - sensor read failure confirmed",
                        "conditions": [{"condition": "has_dash_values == True"}],
                        "action_groups": [{"actions": [{"goto": {"step_id": "5"}}]}]
                    },
                    {
                        "action_id": "2",
                        "name": "no_sensor_failure",
                        "description": "No dash values - proceed to voltage validation",
                        "conditions": [{"condition": "has_dash_values == False"}],
                        "action_groups": [{"actions": [{"goto": {"step_id": "2"}}]}]
                    }
                ]
            },
            {
                "step_id": "2",
                "name": "validate_input_voltage",
                "description": "Check the Input Voltage value for the Fan Tray. A value of 0 or greater than 60 volts indicates a failure condition.",
                "validation": {
                    "eval_cli": {
                        "commands": ["show environment voltage | begin 0/FT{{ fan_tray_id }}"],
                        "pattern": "0/FT{{ fan_tray_id }}[\\s]+[\\S]+[\\s]+([\\d.]+)",
                        "negate": False,
                        "outputs": [
                            {"name": "input_voltage", "source": "{{ result.groups[0] }}", "type": "float", "description": "Input voltage reading for the Fan Tray"}
                        ]
                    }
                },
                "action_select": [
                    {
                        "action_id": "1",
                        "name": "voltage_zero",
                        "description": "Input voltage is 0 - Fan Tray is faulty",
                        "conditions": [{"condition": "input_voltage == 0"}],
                        "action_groups": [{"actions": [{"goto": {"step_id": "5"}}]}]
                    },
                    {
                        "action_id": "2",
                        "name": "voltage_too_high",
                        "description": "Input voltage exceeds 60V - Fan Tray is faulty",
                        "conditions": [{"condition": "input_voltage > 60"}],
                        "action_groups": [{"actions": [{"goto": {"step_id": "5"}}]}]
                    },
                    {
                        "action_id": "3",
                        "name": "voltage_normal",
                        "description": "Input voltage is within normal range - proceed to current validation",
                        "conditions": [{"condition": "input_voltage > 0 and input_voltage <= 60"}],
                        "action_groups": [{"actions": [{"goto": {"step_id": "3"}}]}]
                    }
                ]
            },
            {
                "step_id": "3",
                "name": "validate_input_current",
                "description": "Check the Input Current value for the Fan Tray. A value of 0 indicates a failure condition.",
                "validation": {
                    "eval_cli": {
                        "commands": ["show environment current | begin 0/FT{{ fan_tray_id }}"],
                        "pattern": "0/FT{{ fan_tray_id }}[\\s]+[\\S]+[\\s]+([\\d.]+)",
                        "negate": False,
                        "outputs": [
                            {"name": "input_current", "source": "{{ result.groups[0] }}", "type": "float", "description": "Input current reading"}
                        ]
                    }
                },
                "action_select": [
                    {
                        "action_id": "1",
                        "name": "current_zero",
                        "description": "Input current is 0 - Fan Tray is faulty",
                        "conditions": [{"condition": "input_current == 0"}],
                        "action_groups": [{"actions": [{"goto": {"step_id": "5"}}]}]
                    },
                    {
                        "action_id": "2",
                        "name": "current_normal",
                        "description": "Input current is normal - proceed to fault determination",
                        "conditions": [{"condition": "input_current > 0"}],
                        "action_groups": [{"actions": [{"goto": {"step_id": "4"}}]}]
                    }
                ]
            },
            {
                "step_id": "4",
                "name": "all_values_normal",
                "description": "All validation checks passed with normal values. Monitor for additional alarms or escalate if issue persists.",
                "validation": {
                    "eval_logs": {
                        "lookback_time": 300,
                        "pattern": "PKT_INFRA-FM-.*FAULT.*(voltage|current|thermal).*0/FT{{ fan_tray_id }}",
                        "outputs": [
                            {"name": "recent_alarms_found", "source": "{{ result.matched }}", "type": "boolean", "description": "True if recent related alarms are still occurring"}
                        ]
                    }
                },
                "action_select": [
                    {
                        "action_id": "1",
                        "name": "no_recent_alarms",
                        "description": "No recent alarms found - issue may be intermittent, resolve",
                        "conditions": [{"condition": "recent_alarms_found == False"}],
                        "action_groups": [{"actions": [{"resolve": {"message": "Fan Tray 0/FT{{ fan_tray_id }} validation passed. All voltage and current readings are normal."}}]}]
                    },
                    {
                        "action_id": "2",
                        "name": "alarms_persist",
                        "description": "Alarms persist but no explicit failure - escalate to TAC",
                        "conditions": [{"condition": "recent_alarms_found == True"}],
                        "action_groups": [{"actions": [{"escalate": {"type": "open_support_case", "message": "Fan Tray 0/FT{{ fan_tray_id }} has persistent alarms but all validation checks passed. Further investigation required."}}]}]
                    }
                ]
            },
            {
                "step_id": "5",
                "name": "process_rma",
                "description": "Fan Tray is confirmed faulty. Collect diagnostic data and initiate RMA.",
                "validation": {
                    "eval_cli": {
                        "commands": [
                            "show environment all location 0/FT{{ fan_tray_id }}",
                            "show environment voltage | begin 0/FT{{ fan_tray_id }}",
                            "show environment current | begin 0/FT{{ fan_tray_id }}"
                        ],
                        "pattern": ".*",
                        "negate": False,
                        "outputs": [
                            {"name": "diagnostic_output", "source": "{{ result.output }}", "type": "string", "description": "Combined diagnostic output for RMA evidence"}
                        ]
                    }
                },
                "action_select": [
                    {
                        "action_id": "1",
                        "name": "initiate_rma",
                        "description": "Initiate RMA for the faulty Fan Tray",
                        "conditions": [{"condition": "default"}],
                        "action_groups": [{"actions": [{"escalate": {"type": "rma", "message": "Fan Tray 0/FT{{ fan_tray_id }} has been confirmed faulty. RMA is required for replacement.", "component": "0/FT{{ fan_tray_id }}", "data": {"fan_tray_id": "{{ fan_tray_id }}", "diagnostic_output": "{{ diagnostic_output }}"}}}]}]
                    }
                ]
            }
        ]
    }
]

# Health Rules, CLI Collections, Data Sources remain the same as before
# (They weren't part of the IETF spec so no changes needed)

async def seed_data():
    """Seed IETF-compliant demo data via API calls."""
    async with httpx.AsyncClient(timeout=30.0) as client:
        print("=" * 70)
        print("ODIS Demo Data Seeder - IETF/NMOP Compliant")
        print("Aligned with fault-intelligence-data-models specification")
        print("=" * 70)
        
        # Clear existing data
        print("\nClearing existing data...")
        for endpoint in ['signatures', 'workflows']:
            try:
                resp = await client.get(f"{BASE_URL}/{endpoint}/?page_size=100")
                if resp.status_code == 200:
                    data = resp.json()
                    items = data.get('items', data) if isinstance(data, dict) else data
                    for item in items:
                        if 'id' in item:
                            await client.delete(f"{BASE_URL}/{endpoint}/{item['id']}")
                    print(f"  Cleared {endpoint}")
            except Exception as e:
                print(f"  Could not clear {endpoint}: {e}")
        
        # Seed Fault Signatures (IETF compliant)
        print("\n[1/2] Creating IETF-Compliant Fault Signatures...")
        sig_ids = {}
        for idx, sig in enumerate(FAULT_SIGNATURES):
            try:
                resp = await client.post(f"{BASE_URL}/signatures/", json=sig)
                if resp.status_code == 201:
                    data = resp.json()
                    sig_ids[idx + 1] = data["id"]
                    events_count = len(sig['conditions'].get('events', []))
                    logic = sig['conditions'].get('logic', '1')
                    has_clear = any(e.get('clear_event') for e in sig['conditions'].get('events', []))
                    print(f"  [OK] {sig['name']}")
                    print(f"       Priority: {sig.get('priority', 5)} | Logic: {logic} | Events: {events_count}" + (" | Auto-Clear" if has_clear else ""))
                else:
                    print(f"  [FAIL] {sig['name']} - {resp.status_code}: {resp.text[:100]}")
            except Exception as e:
                print(f"  [ERR] {sig['name']} - {e}")
        
        # Update workflow signature IDs
        for wf in REPAIR_WORKFLOWS:
            if wf['signature_id'] in sig_ids:
                wf['signature_id'] = sig_ids[wf['signature_id']]
        
        # Seed Repair Workflows (IETF compliant)
        print("\n[2/2] Creating IETF-Compliant Repair Action Workflows...")
        for wf in REPAIR_WORKFLOWS:
            try:
                resp = await client.post(f"{BASE_URL}/workflows/", json=wf)
                if resp.status_code == 201:
                    steps_count = len(wf.get('steps', []))
                    print(f"  [OK] {wf['metadata']['name']}")
                    print(f"       Steps: {steps_count} | Inputs: {len(wf.get('inputs', []))}")
                else:
                    print(f"  [FAIL] {wf['metadata']['name']} - {resp.status_code}: {resp.text[:200]}")
            except Exception as e:
                print(f"  [ERR] {wf['metadata']['name']} - {e}")
        
        print("\n" + "=" * 70)
        print("IETF-Compliant Demo Data Complete!")
        print("=" * 70)
        print("\nIETF Compliance Features:")
        print("  - Fault Signatures use 'logic' expression over event IDs")
        print("  - Events have 'evaluation' container with type/value/parameters")
        print("  - Clear events with pattern and lookback_period")
        print("  - Metadata includes priority, symptom, os_versions")
        print("  - Workflows use structured validation (eval_cli, eval_logs)")
        print("  - Action selection with conditions and action_groups")
        print("=" * 70)


if __name__ == "__main__":
    asyncio.run(seed_data())
