#!/usr/bin/env python3
"""Seed script with examples from Appendix F: Sample Deliverables.

These examples match the exact schema and format specified in the PRD.
"""
import asyncio
import httpx

BASE_URL = "http://localhost:8000/api/v1"

# ============================================================================
# FAULT SIGNATURE - PSU_OVER_VOLTAGE_FAULT (from Appendix F)
# ============================================================================
FAULT_SIGNATURES = [
    {
        "name": "PSU_OVER_VOLTAGE_FAULT",
        "severity": "CRITICAL",
        "priority": 1,
        "symptom": "Power Supply Over Voltage",
        "description": """Detects power supply unit over-voltage conditions that may 
indicate imminent PSU failure or power quality issues.
Matched by syslog pattern or voltage threshold exceeded.""",
        "product_ids": ["8201-SYS", "8202-SYS", "8808-SYS", "N9K-C93180YC-EX"],
        "os_versions": ["IOS-XR >= 7.5.0", "NX-OS >= 10.2"],
        "component": "PSU",
        "tags": ["power", "hardware", "environmental"],
        "conditions": {
            "logic": "1 OR 2",
            "logic_lookback_time": 300,
            "events": [
                {
                    "id": 1,
                    "type": "syslog",
                    "message_type": "PSU_ENVMON-4-PSU_OV",
                    "message_sample": "PSU_ENVMON-4-PSU_OV: over-voltage detected on slot 0",
                    "evaluation": {
                        "type": "regex",
                        "value": "PSU_ENVMON-4-PSU_OV:.*over-?voltage.*slot\\s+(\\d+)",
                        "parameters": [
                            {"type": "extract_to_variable", "name": "psu_slot", "source": "match.group(1)", "description": "PSU slot number"}
                        ]
                    },
                    "match_count": 1,
                    "match_period": 0,
                    "clear_event": {
                        "pattern": "PSU_ENVMON-5-PSU_OK:.*slot\\s+(\\d+)",
                        "lookback_period": 1200
                    }
                },
                {
                    "id": 2,
                    "type": "telemetry",
                    "path": "/components/component[name=PSU*]/state/voltage",
                    "message_sample": "Voltage: 12.8V",
                    "evaluation": {
                        "type": "threshold",
                        "value": "12.6",
                        "operator": "gt",
                        "threshold_value": 12.6
                    },
                    "match_count": 3,
                    "match_period": 60
                }
            ]
        }
    },
    {
        "name": "FAN_TRAY_HARDWARE_FAILURE",
        "severity": "CRITICAL",
        "priority": 1,
        "symptom": "EQUIPMENT_FAILURE",
        "description": """Fan Tray voltage, current, or thermal failure detected via syslog alarm.
Single fan tray failure typically allows continued operation with reduced cooling margin.""",
        "product_ids": ["8808-SYS", "8818-SYS", "8201-SYS", "8202-SYS"],
        "os_versions": ["IOS-XR >= 7.5.0"],
        "component": "FAN",
        "tags": ["thermal", "voltage", "fan-tray", "hardware", "environmental"],
        "conditions": {
            "logic": "1",
            "logic_lookback_time": 300,
            "events": [
                {
                    "id": 1,
                    "type": "syslog",
                    "message_type": "PKT_INFRA-FM-2-FAULT_CRITICAL",
                    "message_sample": "PKT_INFRA-FM-2-FAULT_CRITICAL: voltage alarm on FT0",
                    "evaluation": {
                        "type": "regex",
                        "value": "PKT_INFRA-FM-[2-4]-FAULT_(CRITICAL|MAJOR|MINOR).*FT(\\d+)",
                        "parameters": [
                            {"type": "extract_to_variable", "name": "severity", "source": "match.group(1)", "description": "Alarm severity"},
                            {"type": "extract_to_variable", "name": "fan_tray_id", "source": "match.group(2)", "description": "Fan tray number"}
                        ]
                    },
                    "match_count": 1,
                    "match_period": 0,
                    "clear_event": {
                        "pattern": "PKT_INFRA-FM-.*FAULT.*CLEAR.*FT(\\d+)",
                        "lookback_period": 1200
                    }
                }
            ]
        }
    }
]

# ============================================================================
# REMEDIATION GUIDE - Fan Tray Hardware Failure (from Appendix F - Markdown)
# ============================================================================
FAN_TRAY_REMEDIATION_MARKDOWN = """### Remediation Guide: Fan Tray Hardware Failure

**Fault Condition:** Fan Tray voltage, current, or thermal failure detected via syslog alarm.

**Applicable Products:** Cisco 8000 Series routers running IOS XR

**Triggering Event:** Syslog message matching pattern `PKT_INFRA-FM-[2-4]-FAULT_(CRITICAL|MAJOR|MINOR).*FT\\d+`

**Operational Impact:** Potential thermal degradation if multiple fan trays fail; single fan tray failure typically allows continued operation with reduced cooling margin.

**Related Defects:** CSCxx12345 (Fan controller firmware issue in specific releases)

---

#### Overview

This guide provides step-by-step instructions to identify a faulty fan tray triggered by voltage, current, or thermal events, validate the failure, and process an RMA on Cisco 8000 Series running IOS XR.

#### Prerequisites

* Administrative access to the affected device
* Serial number and contract information for RMA processing

---

#### Step 1: Identify Faulted Fan Tray Location

Review the triggering syslog event to confirm the specific fan tray location that requires attention.

**Actions:**
1. Check the syslog message for the fan tray location (e.g., `0/FT0`, `0/FT1`)
2. Record the `fan_tray_id` extracted from the alarm

**Sample Syslog Output:**
```
envmon[156]: %PKT_INFRA-FM-2-FAULT_CRITICAL : ALARM_CRITICAL :low voltage alarm :DECLARE :0/FT0: Input_Vol
```

**Expected Outcome:** Fan tray location is identified and confirmed.

---

#### Step 2: Check Fan Tray Environment Status

Execute CLI commands to gather voltage, current, and power information for the affected fan tray.

**Actions:**
1. Run: `show environment all location 0/FT<fan_tray_id>`
2. Check for dash (`-`) values in `Input_Vol`, `Input_Cur`, or `Power Used` fields
3. A dash indicates sensor read failure and confirms hardware fault

**Sample CLI Output (Healthy):**
```
RP/0/RP0/CPU0:router#show environment all location 0/FT1
Location  VOLTAGE                Value    Crit   Minor   Minor   Crit
          Sensor                 (mV)     (Lo)   (Lo)    (Hi)    (Hi)
-------------------------------------------------------------------------
0/FT1     Input_Vol              54200    47000  50500   56000   57500

Location  CURRENT                Value    
          Sensor                 (mA)    
-------------------------------------------------------------------------
0/FT1     Input_Cur              2800
```

**Sample CLI Output (Faulty):**
```
RP/0/RP0/CPU0:router#show environment all location 0/FT1
Location  VOLTAGE                Value    Crit   Minor   Minor   Crit
          Sensor                 (mV)     (Lo)   (Lo)    (Hi)    (Hi)
-------------------------------------------------------------------------
0/FT1     Input_Vol              -        47000  50500   56000   57500

Location  CURRENT                Value    
          Sensor                 (mA)    
-------------------------------------------------------------------------
0/FT1     Input_Cur              -
```

**Decision Point:** If any field shows a dash (`-`), proceed to Step 5 (Process RMA). Otherwise, continue to Step 3.

---

#### Step 3: Validate Input Voltage

Check the input voltage value for the fan tray.

**Actions:**
1. Run: `show environment voltage | begin 0/FT<fan_tray_id>`
2. Verify input voltage is within normal range (not 0 and not >60V)

**Failure Conditions:**
* Input voltage equals 0
* Input voltage exceeds 60,000 mV

**Decision Point:** If a failure condition is detected, proceed to Step 5 (Process RMA). Otherwise, continue to Step 4.

---

#### Step 4: Validate Input Current

Check the input current value for the fan tray.

**Actions:**
1. Run: `show environment current | begin 0/FT<fan_tray_id>`
2. Verify input current is not 0

**Failure Condition:**
* Input current equals 0

**Decision Point:** If a failure condition is detected, proceed to Step 5 (Process RMA). Otherwise, proceed to Step 6.

---

#### Step 5: Process RMA

If the fan tray is confirmed faulty, initiate an RMA with Cisco TAC.

**Actions:**
1. Open an RMA case with Cisco TAC
2. Provide the syslog messages and CLI output as evidence
3. Include the fan tray location and all collected diagnostic data

**Expected Outcome:** RMA is initiated for the faulty fan tray.

**Next Step:** After replacement, proceed to Step 7.

---

#### Step 6: Monitor for Additional Alarms

If no explicit failure conditions are found but the alarm was triggered, the condition may be transient.

**Actions:**
1. Clear the alarm if supported
2. Monitor for recurrence over the next 24-48 hours
3. If alarms persist, open a support case with Cisco TAC for further investigation

**Expected Outcome:** Transient condition is confirmed and documented, or escalated for investigation.

---

#### Step 7: Verify Replacement (Post-RMA)

After the replacement fan tray is installed, verify proper operation.

**Actions:**
1. Confirm no dash values in environment status
2. Verify voltage and current are within normal ranges
3. Confirm all related alarms have cleared

**CLI Commands:**
```
show environment all location 0/FT<fan_tray_id>
show environment voltage | begin 0/FT<fan_tray_id>
show environment current | begin 0/FT<fan_tray_id>
```

**Expected Outcome:** Replacement fan tray is operational and healthy.

---

#### Escalation

**Condition:** If alarms persist but no explicit failure conditions are found.

**Action:** Open a support case with Cisco TAC for further investigation.
"""

REMEDIATION_GUIDES = [
    {
        "signature_id": 2,  # FAN_TRAY_HARDWARE_FAILURE
        "title": "Remediation Guide: Fan Tray Hardware Failure",
        "fault_condition": "Fan Tray voltage, current, or thermal failure detected via syslog alarm.",
        "applicable_products": "Cisco 8000 Series routers running IOS XR",
        "triggering_event": "Syslog message matching pattern `PKT_INFRA-FM-[2-4]-FAULT_(CRITICAL|MAJOR|MINOR).*FT\\d+`",
        "operational_impact": "Potential thermal degradation if multiple fan trays fail; single fan tray failure typically allows continued operation with reduced cooling margin.",
        "related_defects": "CSCxx12345 (Fan controller firmware issue in specific releases)",
        "overview": "This guide provides step-by-step instructions to identify a faulty fan tray triggered by voltage, current, or thermal events, validate the failure, and process an RMA on Cisco 8000 Series running IOS XR.",
        "escalation_condition": "If alarms persist but no explicit failure conditions are found.",
        "escalation_action": "Open a support case with Cisco TAC for further investigation.",
        "markdown_content": FAN_TRAY_REMEDIATION_MARKDOWN,
        "steps": [
            {
                "step": 1,
                "name": "Identify Faulted Fan Tray Location",
                "description": "Review the triggering syslog event to confirm the specific fan tray location that requires attention.",
                "action": "Check the syslog message for the fan tray location (e.g., 0/FT0, 0/FT1) and record the fan_tray_id extracted from the alarm.",
                "expected_outcome": "Fan tray location is identified and confirmed.",
                "cli_commands": [],
                "sample_cli_output": {
                    "healthy": None,
                    "faulty": "envmon[156]: %PKT_INFRA-FM-2-FAULT_CRITICAL : ALARM_CRITICAL :low voltage alarm :DECLARE :0/FT0: Input_Vol"
                }
            },
            {
                "step": 2,
                "name": "Check Fan Tray Environment Status",
                "description": "Execute CLI commands to gather voltage, current, and power information for the affected fan tray.",
                "action": "Run show environment all location 0/FT<fan_tray_id> and check for dash values.",
                "expected_outcome": "Environment status is retrieved and analyzed.",
                "cli_commands": ["show environment all location 0/FT{{ fan_tray_id }}"],
                "sample_cli_output": {
                    "healthy": "0/FT1     Input_Vol              54200    47000  50500   56000   57500",
                    "faulty": "0/FT1     Input_Vol              -        47000  50500   56000   57500"
                },
                "decision_point": "If any field shows a dash (-), proceed to Step 5 (Process RMA). Otherwise, continue to Step 3."
            },
            {
                "step": 3,
                "name": "Validate Input Voltage",
                "description": "Check the input voltage value for the fan tray.",
                "action": "Run show environment voltage | begin 0/FT<fan_tray_id> and verify voltage is within normal range.",
                "expected_outcome": "Input voltage is validated.",
                "cli_commands": ["show environment voltage | begin 0/FT{{ fan_tray_id }}"],
                "decision_point": "If voltage is 0 or >60V, proceed to Step 5. Otherwise, continue to Step 4."
            },
            {
                "step": 4,
                "name": "Validate Input Current",
                "description": "Check the input current value for the fan tray.",
                "action": "Run show environment current | begin 0/FT<fan_tray_id> and verify current is not 0.",
                "expected_outcome": "Input current is validated.",
                "cli_commands": ["show environment current | begin 0/FT{{ fan_tray_id }}"],
                "decision_point": "If current is 0, proceed to Step 5. Otherwise, proceed to Step 6."
            },
            {
                "step": 5,
                "name": "Process RMA",
                "description": "If the fan tray is confirmed faulty, initiate an RMA with Cisco TAC.",
                "action": "Open an RMA case with Cisco TAC, provide syslog messages and CLI output as evidence.",
                "expected_outcome": "RMA is initiated for the faulty fan tray.",
                "cli_commands": [],
                "escalation_type": "rma"
            },
            {
                "step": 6,
                "name": "Monitor for Additional Alarms",
                "description": "If no explicit failure conditions are found but the alarm was triggered, the condition may be transient.",
                "action": "Clear the alarm if supported, monitor for recurrence over 24-48 hours.",
                "expected_outcome": "Transient condition is confirmed and documented, or escalated for investigation.",
                "cli_commands": []
            },
            {
                "step": 7,
                "name": "Verify Replacement (Post-RMA)",
                "description": "After the replacement fan tray is installed, verify proper operation.",
                "action": "Confirm no dash values, verify voltage and current are normal, confirm alarms cleared.",
                "expected_outcome": "Replacement fan tray is operational and healthy.",
                "cli_commands": [
                    "show environment all location 0/FT{{ fan_tray_id }}",
                    "show environment voltage | begin 0/FT{{ fan_tray_id }}",
                    "show environment current | begin 0/FT{{ fan_tray_id }}"
                ]
            }
        ]
    }
]

# ============================================================================
# REPAIR ACTION WORKFLOW - FAN_TRAY_THERMAL_FAULT_REPAIR (from Appendix F)
# ============================================================================
REPAIR_WORKFLOWS = [
    {
        "signature_id": 2,  # FAN_TRAY_HARDWARE_FAILURE
        "metadata": {
            "name": "FAN_TRAY_THERMAL_FAULT_REPAIR",
            "description": """Repair action workflow for Fan Tray thermal/voltage fault on Cisco 8000 Series.
This workflow validates the Fan Tray status, checks voltage and current readings,
and determines if an RMA is required.""",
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
                        "outputs": [
                            {
                                "name": "has_dash_values",
                                "source": "{{ result.matched }}",
                                "type": "boolean",
                                "description": "True if dash values found indicating sensor failure"
                            }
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
                        "outputs": [
                            {
                                "name": "input_voltage",
                                "source": "{{ result.groups[0] }}",
                                "type": "float",
                                "description": "Input voltage reading for the Fan Tray"
                            }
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
                        "outputs": [
                            {
                                "name": "input_current",
                                "source": "{{ result.groups[0] }}",
                                "type": "float",
                                "description": "Input current reading for the Fan Tray"
                            }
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
                            {
                                "name": "recent_alarms_found",
                                "source": "{{ result.matched }}",
                                "type": "boolean",
                                "description": "True if recent related alarms are still occurring"
                            }
                        ]
                    }
                },
                "action_select": [
                    {
                        "action_id": "1",
                        "name": "no_recent_alarms",
                        "description": "No recent alarms found - issue may be intermittent, resolve",
                        "conditions": [{"condition": "recent_alarms_found == False"}],
                        "action_groups": [{"actions": [{"resolve": {"message": "Fan Tray 0/FT{{ fan_tray_id }} validation passed. All voltage and current readings are normal. No recent alarms detected."}}]}]
                    },
                    {
                        "action_id": "2",
                        "name": "alarms_persist",
                        "description": "Alarms persist but no explicit failure - escalate to TAC",
                        "conditions": [{"condition": "recent_alarms_found == True"}],
                        "action_groups": [{"actions": [{"escalate": {"type": "open_support_case", "message": "Fan Tray 0/FT{{ fan_tray_id }} has persistent alarms but all validation checks passed. Further investigation by Cisco TAC is required.", "data": ["Recent alarm messages", "CLI diagnostic output from all validation steps", "Timeline of when the alarms started"]}}]}]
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
                        "outputs": [
                            {
                                "name": "diagnostic_output",
                                "source": "{{ result.output }}",
                                "type": "string",
                                "description": "Combined diagnostic output for RMA evidence"
                            }
                        ]
                    }
                },
                "action_select": [
                    {
                        "action_id": "1",
                        "name": "initiate_rma",
                        "description": "Initiate RMA for the faulty Fan Tray",
                        "conditions": [{"condition": "default"}],
                        "action_groups": [{"actions": [{"escalate": {"type": "rma", "message": "Fan Tray 0/FT{{ fan_tray_id }} has been confirmed faulty. RMA is required for replacement.", "component": "0/FT{{ fan_tray_id }}", "data": {"fan_tray_id": "{{ fan_tray_id }}", "diagnostic_output": "{{ diagnostic_output }}", "failure_indicators": ["Dash values in environment status", "Input Voltage out of range (0 or >60V)", "Input Current equals 0"]}}}]}]
                    }
                ]
            },
            {
                "step_id": "6",
                "name": "verify_replacement",
                "description": "After the replacement Fan Tray is installed, verify proper operation. This step is executed after manual intervention confirms replacement.",
                "validation": {
                    "and": [
                        {
                            "eval_cli": {
                                "commands": ["show environment all location 0/FT{{ fan_tray_id }}"],
                                "pattern": "(Input_Vol|Input_Cur|Power Used)[\\s]+[-]",
                                "negate": True,
                                "outputs": [{"name": "no_dash_values", "source": "{{ result.matched }}", "type": "boolean", "description": "True if no dash values found (healthy)"}]
                            }
                        },
                        {
                            "eval_cli": {
                                "commands": ["show environment voltage | begin 0/FT{{ fan_tray_id }}"],
                                "pattern": "0/FT{{ fan_tray_id }}[\\s]+[\\S]+[\\s]+([\\d.]+)",
                                "outputs": [{"name": "replacement_voltage", "source": "{{ result.groups[0] }}", "type": "float", "description": "Voltage reading after replacement"}]
                            }
                        },
                        {
                            "eval_cli": {
                                "commands": ["show environment current | begin 0/FT{{ fan_tray_id }}"],
                                "pattern": "0/FT{{ fan_tray_id }}[\\s]+[\\S]+[\\s]+([\\d.]+)",
                                "outputs": [{"name": "replacement_current", "source": "{{ result.groups[0] }}", "type": "float", "description": "Current reading after replacement"}]
                            }
                        }
                    ]
                },
                "action_select": [
                    {
                        "action_id": "1",
                        "name": "replacement_healthy",
                        "description": "Replacement Fan Tray is operational and healthy",
                        "conditions": [{"condition": "no_dash_values == True and replacement_voltage > 0 and replacement_voltage <= 60 and replacement_current > 0"}],
                        "action_groups": [{"actions": [{"resolve": {"message": "Replacement Fan Tray 0/FT{{ fan_tray_id }} is operational. Voltage: {{ replacement_voltage }}V, Current: {{ replacement_current }}A. All alarms should clear shortly."}}]}]
                    },
                    {
                        "action_id": "2",
                        "name": "replacement_still_faulty",
                        "description": "Replacement Fan Tray is still showing issues",
                        "conditions": [{"condition": "default"}],
                        "action_groups": [{"actions": [{"escalate": {"type": "open_support_case", "message": "Replacement Fan Tray 0/FT{{ fan_tray_id }} is still showing failure conditions. Further investigation by Cisco TAC is required."}}]}]
                    }
                ]
            }
        ]
    }
]

# ============================================================================
# DIAGNOSTIC DATA COLLECTION LIST - OPTICS_TRANSCEIVER_DIAGNOSTICS (from Appendix F)
# ============================================================================
DIAGNOSTIC_COLLECTIONS = [
    {
        "collection_id": "OPTICS_TRANSCEIVER_DIAGNOSTICS",
        "name": "Optics Transceiver Diagnostics",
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
]

# ============================================================================
# DIAGNOSTIC DATA PARSER - PARSE_OPTICS_CONTROLLER (from Appendix F)
# ============================================================================
DIAGNOSTIC_PARSERS = [
    {
        "parser_id": "PARSE_OPTICS_CONTROLLER",
        "name": "Parse Optics Controller Output",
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
                    {
                        "name": "interface_name",
                        "pattern": "Controller State:\\s+(?P<interface_name>\\S+)",
                        "type": "string",
                        "required": True
                    },
                    {
                        "name": "laser_state",
                        "pattern": "Laser State:\\s+(?P<laser_state>\\w+)",
                        "type": "string",
                        "required": True
                    },
                    {
                        "name": "tx_power_dbm",
                        "pattern": "Transmit Power\\s+=\\s+(?P<tx_power_dbm>[-\\d.]+)\\s+dBm",
                        "type": "float",
                        "required": True
                    },
                    {
                        "name": "rx_power_dbm",
                        "pattern": "Receive Power\\s+=\\s+(?P<rx_power_dbm>[-\\d.]+)\\s+dBm",
                        "type": "float",
                        "required": True
                    },
                    {
                        "name": "laser_bias_ma",
                        "pattern": "Laser Bias Current\\s+=\\s+(?P<laser_bias_ma>[\\d.]+)\\s+mA",
                        "type": "float",
                        "required": False
                    },
                    {
                        "name": "temperature_c",
                        "pattern": "Module Temperature\\s+=\\s+(?P<temperature_c>[\\d.]+)\\s+Celsius",
                        "type": "float",
                        "required": False
                    },
                    {
                        "name": "voltage_v",
                        "pattern": "Module Voltage\\s+=\\s+(?P<voltage_v>[\\d.]+)\\s+V",
                        "type": "float",
                        "required": False
                    },
                    {
                        "name": "tx_power_high_alarm",
                        "pattern": "Tx Power High Alarm\\s+=\\s+(?P<tx_power_high_alarm>[-\\d.]+)",
                        "type": "float",
                        "required": False
                    },
                    {
                        "name": "tx_power_low_alarm",
                        "pattern": "Tx Power Low Alarm\\s+=\\s+(?P<tx_power_low_alarm>[-\\d.]+)",
                        "type": "float",
                        "required": False
                    },
                    {
                        "name": "rx_power_high_alarm",
                        "pattern": "Rx Power High Alarm\\s+=\\s+(?P<rx_power_high_alarm>[-\\d.]+)",
                        "type": "float",
                        "required": False
                    },
                    {
                        "name": "rx_power_low_alarm",
                        "pattern": "Rx Power Low Alarm\\s+=\\s+(?P<rx_power_low_alarm>[-\\d.]+)",
                        "type": "float",
                        "required": False
                    },
                    {
                        "name": "lane_data",
                        "pattern": "Lane\\s+(?P<lane_id>\\d+).*?TX Power\\s+(?P<lane_tx_power>[-\\d.]+).*?RX Power\\s+(?P<lane_rx_power>[-\\d.]+)",
                        "type": "list",
                        "required": False
                    }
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
]

# ============================================================================
# HEALTH CHECK RULE - OPTICS_DOM_HEALTH_CHECK (from Appendix F)
# ============================================================================
HEALTH_CHECK_RULES = [
    {
        "rule_id": "OPTICS_DOM_HEALTH_CHECK",
        "name": "Optics DOM Health Check",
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
                    "threshold": {
                        "field": "rx_power_dbm",
                        "operator": "lt",
                        "value": -25.0,
                        "unit": "dBm"
                    }
                },
                "result": {
                    "healthy": "RX power is within acceptable range",
                    "unhealthy": "RX power is critically low (< -25.0 dBm)"
                }
            },
            {
                "id": "rx_power_low_warning",
                "name": "RX Power Below Warning Threshold",
                "description": "Checks if receive optical power is approaching the low alarm threshold. Early warning for degrading optical path.",
                "eval": {
                    "type": "range",
                    "range": {
                        "field": "rx_power_dbm",
                        "min": -25.0,
                        "max": -20.0,
                        "unit": "dBm"
                    }
                },
                "result": {
                    "healthy": "RX power is above warning threshold",
                    "unhealthy": "RX power is in warning range (-25.0 to -20.0 dBm)"
                }
            },
            {
                "id": "rx_power_high_critical",
                "name": "RX Power Above Critical Threshold",
                "description": "Checks if receive optical power exceeds the high alarm threshold. Over-power condition may damage receiver components.",
                "eval": {
                    "type": "threshold",
                    "threshold": {
                        "field": "rx_power_dbm",
                        "operator": "gt",
                        "value": 3.0,
                        "unit": "dBm"
                    }
                },
                "result": {
                    "healthy": "RX power is not over-threshold",
                    "unhealthy": "RX power is critically high (> 3.0 dBm) - receiver damage risk"
                }
            },
            {
                "id": "tx_power_low_critical",
                "name": "TX Power Below Critical Threshold",
                "description": "Checks if transmit optical power has dropped below acceptable levels. May indicate laser degradation or power supply issues.",
                "eval": {
                    "type": "threshold",
                    "threshold": {
                        "field": "tx_power_dbm",
                        "operator": "lt",
                        "value": -10.0,
                        "unit": "dBm"
                    }
                },
                "result": {
                    "healthy": "TX power is within acceptable range",
                    "unhealthy": "TX power is critically low (< -10.0 dBm)"
                }
            },
            {
                "id": "tx_power_using_dom_threshold",
                "name": "TX Power vs DOM Threshold",
                "description": "Compares current TX power against the transceiver's reported alarm thresholds.",
                "eval": {
                    "type": "expression",
                    "expression": {
                        "formula": "tx_power_dbm < tx_power_low_alarm",
                        "variables": ["tx_power_dbm", "tx_power_low_alarm"]
                    }
                },
                "result": {
                    "healthy": "TX power is above DOM low alarm threshold",
                    "unhealthy": "TX power has crossed the transceiver's low alarm threshold"
                }
            },
            {
                "id": "laser_state_off",
                "name": "Laser State Unexpected Off",
                "description": "Verifies the laser is in expected state. Unexpected 'Off' state on an active interface indicates a fault condition.",
                "eval": {
                    "type": "pattern",
                    "pattern": {
                        "field": "laser_state",
                        "regex": "^Off$",
                        "match": False
                    }
                },
                "result": {
                    "healthy": "Laser is in 'On' state",
                    "unhealthy": "Laser is unexpectedly 'Off' on active interface"
                }
            },
            {
                "id": "temperature_high_critical",
                "name": "Module Temperature Critical",
                "description": "Checks if transceiver module temperature exceeds safe operating range. High temperature accelerates component degradation.",
                "eval": {
                    "type": "threshold",
                    "threshold": {
                        "field": "temperature_c",
                        "operator": "gt",
                        "value": 75.0,
                        "unit": "Celsius"
                    }
                },
                "result": {
                    "healthy": "Module temperature is within safe range",
                    "unhealthy": "Module temperature is critically high (> 75C)"
                }
            },
            {
                "id": "temperature_high_warning",
                "name": "Module Temperature Warning",
                "description": "Early warning for elevated module temperature.",
                "eval": {
                    "type": "range",
                    "range": {
                        "field": "temperature_c",
                        "min": 65.0,
                        "max": 75.0,
                        "unit": "Celsius"
                    }
                },
                "result": {
                    "healthy": "Module temperature is below warning level",
                    "unhealthy": "Module temperature is elevated (65-75C) - monitor closely"
                }
            },
            {
                "id": "rx_power_degrading",
                "name": "RX Power Degradation Trend",
                "description": "Detects gradual RX power degradation over time, indicating potential fiber aging or connector contamination.",
                "eval": {
                    "type": "trend",
                    "trend": {
                        "field": "rx_power_dbm",
                        "window": "7d",
                        "direction": "decreasing",
                        "rate": 0.5
                    }
                },
                "result": {
                    "healthy": "RX power is stable over the past 7 days",
                    "unhealthy": "RX power is degrading (> 0.5 dB loss in 7 days)"
                }
            },
            {
                "id": "lane_power_imbalance",
                "name": "Multi-Lane Power Imbalance",
                "description": "Checks for significant power variation between lanes in multi-lane transceivers (QSFP28, QSFP-DD).",
                "eval": {
                    "type": "expression",
                    "expression": {
                        "formula": "max(lanes.tx_power) - min(lanes.tx_power) > 3.0",
                        "variables": ["lanes"]
                    }
                },
                "result": {
                    "healthy": "Lane power is balanced (< 3 dB variance)",
                    "unhealthy": "Significant power imbalance between lanes (> 3 dB)"
                }
            }
        ],
        "actions": [
            {
                "trigger": "rx_power_low_critical",
                "type": "alert",
                "priority": "immediate",
                "alert": {
                    "severity": "CRITICAL",
                    "message": "Critical RX power loss detected on {{ interface_name }}. Current: {{ rx_power_dbm }} dBm. Immediate attention required."
                }
            },
            {
                "trigger": "rx_power_low_critical",
                "type": "collect_more",
                "priority": "immediate",
                "collect_more": {
                    "collection_list_ref": "OPTICS_EXTENDED_DIAGNOSTICS"
                }
            },
            {
                "trigger": "rx_power_low_critical",
                "type": "escalate",
                "priority": "immediate",
                "escalate": {
                    "type": "tac_case",
                    "message": "Optical interface {{ interface_name }} has lost RX signal. Collected diagnostics attached. Suspected fiber or remote device issue."
                }
            },
            {
                "trigger": "laser_state_off",
                "type": "alert",
                "priority": "immediate",
                "alert": {
                    "severity": "MAJOR",
                    "message": "Laser unexpectedly off on {{ interface_name }}. This may indicate a hardware fault or administrative action."
                }
            },
            {
                "trigger": "laser_state_off",
                "type": "remediate",
                "priority": "scheduled",
                "remediate": {
                    "workflow_ref": "OPTICS_LASER_RECOVERY_WORKFLOW"
                }
            },
            {
                "trigger": "temperature_high_critical",
                "type": "alert",
                "priority": "immediate",
                "alert": {
                    "severity": "CRITICAL",
                    "message": "Transceiver on {{ interface_name }} is overheating. Temperature: {{ temperature_c }}C. Risk of permanent damage."
                }
            },
            {
                "trigger": "temperature_high_critical",
                "type": "escalate",
                "priority": "immediate",
                "escalate": {
                    "type": "engineering",
                    "message": "Investigate environmental conditions and airflow for {{ interface_name }}."
                }
            },
            {
                "trigger": "rx_power_degrading",
                "type": "alert",
                "priority": "scheduled",
                "alert": {
                    "severity": "WARNING",
                    "message": "Gradual RX power degradation detected on {{ interface_name }}. Consider fiber inspection and connector cleaning."
                }
            },
            {
                "trigger": "lane_power_imbalance",
                "type": "escalate",
                "priority": "scheduled",
                "escalate": {
                    "type": "rma",
                    "message": "Multi-lane transceiver {{ interface_name }} showing lane imbalance. May indicate partial transceiver failure. RMA recommended."
                }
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
]


async def seed_data():
    """Seed the database with Appendix F examples."""
    async with httpx.AsyncClient(timeout=30.0) as client:
        print("=" * 60)
        print("Seeding Appendix F Sample Deliverables")
        print("=" * 60)
        
        # Seed Fault Signatures
        print("\n1. Seeding Fault Signatures...")
        for sig in FAULT_SIGNATURES:
            try:
                response = await client.post(f"{BASE_URL}/signatures/", json=sig)
                if response.status_code in [200, 201]:
                    print(f"   Created: {sig['name']}")
                elif response.status_code == 400 and "already exists" in response.text.lower():
                    print(f"   Exists: {sig['name']}")
                else:
                    print(f"   Error: {sig['name']} - {response.status_code}: {response.text[:100]}")
            except Exception as e:
                print(f"   Error: {sig['name']} - {e}")
        
        # Seed Diagnostic Collections
        print("\n2. Seeding Diagnostic Collections...")
        for col in DIAGNOSTIC_COLLECTIONS:
            try:
                response = await client.post(f"{BASE_URL}/diagnostic-collections/", json=col)
                if response.status_code in [200, 201]:
                    print(f"   Created: {col['name']}")
                elif response.status_code == 400 and "already exists" in response.text.lower():
                    print(f"   Exists: {col['name']}")
                else:
                    print(f"   Error: {col['name']} - {response.status_code}: {response.text[:100]}")
            except Exception as e:
                print(f"   Error: {col['name']} - {e}")
        
        # Seed Diagnostic Parsers
        print("\n3. Seeding Diagnostic Parsers...")
        for parser in DIAGNOSTIC_PARSERS:
            try:
                response = await client.post(f"{BASE_URL}/diagnostic-parsers/", json=parser)
                if response.status_code in [200, 201]:
                    print(f"   Created: {parser['name']}")
                elif response.status_code == 400 and "already exists" in response.text.lower():
                    print(f"   Exists: {parser['name']}")
                else:
                    print(f"   Error: {parser['name']} - {response.status_code}: {response.text[:100]}")
            except Exception as e:
                print(f"   Error: {parser['name']} - {e}")
        
        # Seed Health Check Rules
        print("\n4. Seeding Health Check Rules...")
        for rule in HEALTH_CHECK_RULES:
            try:
                response = await client.post(f"{BASE_URL}/health-check-rules/", json=rule)
                if response.status_code in [200, 201]:
                    print(f"   Created: {rule['name']}")
                elif response.status_code == 400 and "already exists" in response.text.lower():
                    print(f"   Exists: {rule['name']}")
                else:
                    print(f"   Error: {rule['name']} - {response.status_code}: {response.text[:100]}")
            except Exception as e:
                print(f"   Error: {rule['name']} - {e}")
        
        # Seed Remediation Guides (need signature IDs first)
        print("\n5. Seeding Remediation Guides...")
        for guide in REMEDIATION_GUIDES:
            try:
                response = await client.post(f"{BASE_URL}/remediation/", json=guide)
                if response.status_code in [200, 201]:
                    print(f"   Created: {guide['title']}")
                elif response.status_code == 400 and "already exists" in response.text.lower():
                    print(f"   Exists: {guide['title']}")
                else:
                    print(f"   Error: {guide['title']} - {response.status_code}: {response.text[:100]}")
            except Exception as e:
                print(f"   Error: {guide.get('title', 'Unknown')} - {e}")
        
        # Seed Repair Workflows
        print("\n6. Seeding Repair Workflows...")
        for wf in REPAIR_WORKFLOWS:
            try:
                response = await client.post(f"{BASE_URL}/workflows/", json=wf)
                if response.status_code in [200, 201]:
                    print(f"   Created: {wf['workflow_metadata']['name']}")
                elif response.status_code == 400 and "already exists" in response.text.lower():
                    print(f"   Exists: {wf['workflow_metadata']['name']}")
                else:
                    print(f"   Error: {wf['metadata']['name']} - {response.status_code}: {response.text[:100]}")
            except Exception as e:
                print(f"   Error: {wf['metadata'].get('name', 'Unknown')} - {e}")
        
        print("\n" + "=" * 60)
        print("Seeding complete!")
        print("=" * 60)


if __name__ == "__main__":
    asyncio.run(seed_data())
