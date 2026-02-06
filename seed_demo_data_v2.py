"""Enhanced seed demo data for ODIS MVP - Addresses PRD gaps."""
import asyncio
import httpx

BASE_URL = "http://localhost:8000/api/v1"

# ============================================================================
# FAULT SIGNATURES - With Clear Events (PRD Gap #1)
# ============================================================================
FAULT_SIGNATURES = [
    {
        "name": "FAN_TRAY_THERMAL_FAULT",
        "severity": "CRITICAL",
        "description": "A thermal or voltage fault has occurred on a fan tray module. This fault is triggered when the system detects low voltage alarms or invalid sensor read errors on fan tray components.",
        "product_ids": ["8808-SYS", "8818-SYS"],
        "component": "FAN",
        "tags": ["thermal", "voltage", "fan-tray", "hardware"],
        "conditions": [
            {
                "event": {
                    "id": 1,
                    "type": "syslog",
                    "pattern": "PKT_INFRA-FM-2-FAULT_CRITICAL.*voltage alarm.*DECLARE.*\\d+/FT(\\d+).*Input",
                    "parameters": [
                        {"name": "fan_tray_id", "source": "match.group(1)", "type": "string", "description": "Fan tray module number"}
                    ],
                    "match_count": 1,
                    "match_period": 0,
                    "clear_event": {
                        "pattern": "PKT_INFRA-FM-2-FAULT_CRITICAL.*voltage alarm.*CLEAR.*\\d+/FT{{ fan_tray_id }}.*Input",
                        "lookback_period": 1200
                    }
                }
            }
        ]
    },
    {
        "name": "PSU_VOLTAGE_FAULT",
        "severity": "CRITICAL",
        "description": "Power Supply Unit voltage is outside acceptable operating range. This indicates a failing or degraded PSU that requires immediate attention to prevent system shutdown.",
        "product_ids": ["8808-SYS", "8818-SYS", "8804-SYS"],
        "component": "PSU",
        "tags": ["power", "voltage", "hardware", "critical"],
        "conditions": [
            {
                "event": {
                    "id": 1,
                    "type": "syslog",
                    "pattern": "PKT_INFRA-FM-2-FAULT_CRITICAL.*PSU(\\d+).*voltage.*out of range",
                    "parameters": [
                        {"name": "psu_id", "source": "match.group(1)", "type": "string", "description": "PSU slot number"}
                    ],
                    "match_count": 1,
                    "match_period": 0,
                    "clear_event": {
                        "pattern": "PKT_INFRA-FM-2-FAULT_CRITICAL.*PSU{{ psu_id }}.*voltage.*CLEAR",
                        "lookback_period": 600
                    }
                }
            }
        ]
    },
    {
        "name": "LINECARD_ASIC_ERROR",
        "severity": "MAJOR",
        "description": "ASIC error detected on linecard. This may indicate hardware degradation or memory errors that could affect forwarding performance.",
        "product_ids": ["8808-SYS", "8818-SYS"],
        "component": "LINECARD",
        "tags": ["asic", "hardware", "linecard", "silicon-one"],
        "conditions": [
            {
                "event": {
                    "id": 1,
                    "type": "syslog",
                    "pattern": "LC/0/(\\d+)/CPU0.*MEMORY.*ECC.*(correctable|uncorrectable).*error",
                    "parameters": [
                        {"name": "linecard_slot", "source": "match.group(1)", "type": "string", "description": "Linecard slot number"},
                        {"name": "error_type", "source": "match.group(2)", "type": "string", "description": "ECC error type"}
                    ],
                    "match_count": 3,
                    "match_period": 300
                }
            }
        ]
    },
    {
        "name": "OPTICS_RX_POWER_LOW",
        "severity": "WARNING",
        "description": "Optical transceiver receive power is below acceptable threshold. This may indicate fiber degradation, dirty connectors, or failing optics.",
        "product_ids": ["8808-SYS", "8818-SYS", "NCS-5500"],
        "component": "OPTICS",
        "tags": ["optics", "power", "fiber", "transceiver"],
        "conditions": [
            {
                "event": {
                    "id": 1,
                    "type": "syslog",
                    "pattern": "OPTICS-2-RX_POWER_LOW.*(HundredGigE\\d+/\\d+/\\d+/\\d+).*Rx power.*(-?\\d+\\.\\d+).*below",
                    "parameters": [
                        {"name": "interface", "source": "match.group(1)", "type": "string", "description": "Interface name"},
                        {"name": "rx_power_dbm", "source": "match.group(2)", "type": "float", "description": "Receive power in dBm"}
                    ],
                    "match_count": 1,
                    "match_period": 0,
                    "clear_event": {
                        "pattern": "OPTICS-2-RX_POWER_NORMAL.*{{ interface }}",
                        "lookback_period": 3600
                    }
                }
            }
        ]
    },
    {
        "name": "BGP_NEIGHBOR_DOWN",
        "severity": "MAJOR",
        "description": "BGP neighbor session has transitioned to down state. This affects routing convergence and may indicate connectivity or configuration issues.",
        "product_ids": ["8808-SYS", "8818-SYS", "NCS-5500", "ASR-9000"],
        "component": "SOFTWARE",
        "tags": ["bgp", "routing", "neighbor", "session"],
        "conditions": [
            {
                "event": {
                    "id": 1,
                    "type": "syslog",
                    "pattern": "BGP-5-ADJCHANGE.*neighbor (\\d+\\.\\d+\\.\\d+\\.\\d+).*vrf (\\S+).*Down.*reason: (.*)",
                    "parameters": [
                        {"name": "neighbor_ip", "source": "match.group(1)", "type": "string", "description": "BGP neighbor IP"},
                        {"name": "vrf_name", "source": "match.group(2)", "type": "string", "description": "VRF name"},
                        {"name": "down_reason", "source": "match.group(3)", "type": "string", "description": "Reason for session down"}
                    ],
                    "match_count": 1,
                    "match_period": 0,
                    "clear_event": {
                        "pattern": "BGP-5-ADJCHANGE.*neighbor {{ neighbor_ip }}.*vrf {{ vrf_name }}.*Up",
                        "lookback_period": 1800
                    }
                }
            }
        ]
    },
    {
        "name": "INTERFACE_CRC_ERRORS",
        "severity": "WARNING",
        "description": "Interface experiencing elevated CRC errors indicating potential physical layer issues such as cable problems, connector issues, or transceiver degradation.",
        "product_ids": ["8808-SYS", "8818-SYS", "NCS-5500"],
        "component": "INTERFACE",
        "tags": ["interface", "crc", "errors", "physical"],
        "conditions": [
            {
                "event": {
                    "id": 1,
                    "type": "telemetry",
                    "pattern": "interface-counters.*in-crc-errors.*rate > 100",
                    "parameters": [
                        {"name": "interface_name", "source": "sensor_path.interface", "type": "string", "description": "Interface name"},
                        {"name": "crc_rate", "source": "value", "type": "integer", "description": "CRC error rate per second"}
                    ],
                    "match_count": 5,
                    "match_period": 60
                }
            }
        ]
    }
]

# ============================================================================
# REMEDIATION GUIDES - With Sample CLI Outputs (PRD Gap #2)
# ============================================================================
REMEDIATION_GUIDES = [
    {
        "signature_id": 1,  # FAN_TRAY_THERMAL_FAULT
        "overview": "This guide provides step-by-step instructions to identify a faulty Fan Tray triggered by voltage, current, or thermal events, validate the failure, and process an RMA on Cisco 8000 Series running IOS XR.",
        "steps": [
            {
                "step": 1,
                "name": "Check Fan Tray Environment Status",
                "description": "Execute CLI commands to gather voltage, current, and power information for the affected Fan Tray.",
                "action": "Run show environment all command and check for dash '-' values in Input_Vol, Input_Cur, or Power Used fields. A dash indicates sensor read failure and confirms hardware fault.",
                "expected_outcome": "Environment status is collected and reviewed",
                "cli_commands": ["show environment all location 0/FT0", "show environment all location 0/FT1"],
                "sample_cli_output": {
                    "healthy": """RP/0/RP0/CPU0:router#show environment all location 0/FT1
Location  VOLTAGE                                  Value    Crit   Minor   Minor   Crit
          Sensor                                   (mV)     (Lo)   (Lo)    (Hi)    (Hi)
-----------------------------------------------------------------------------------------
0/FT1     P1P2V                                    1184     1080   1110    1290    1320
          Input_Vol                                54200    47000  50500   56000   57500

Location  CURRENT                                  Value    
          Sensor                                   (mA)    
-----------------------------------------------------------------------------------------
0/FT1     Input_Cur                                2800

================================================================================
  Location     Card Type         Power     Power      Status
                                Allocated   Used
                                Watts       Watts
================================================================================
  0/FT1        8808-FAN           687       152        ON""",
                    "faulty": """RP/0/RP0/CPU0:router#show environment all location 0/FT1
Location  VOLTAGE                                  Value    Crit   Minor   Minor   Crit
          Sensor                                   (mV)     (Lo)   (Lo)    (Hi)    (Hi)
-----------------------------------------------------------------------------------------
0/FT1     P1P2V                                    1184     1080   1110    1290    1320
          Input_Vol                                -        47000  50500   56000   57500

Location  CURRENT                                  Value    
          Sensor                                   (mA)    
-----------------------------------------------------------------------------------------
0/FT1     Input_Cur                                -

================================================================================
  Location     Card Type         Power     Power      Status
                                Allocated   Used
                                Watts       Watts
================================================================================
  0/FT1        8808-FAN           687       -          ON"""
                },
                "escalation_type": None
            },
            {
                "step": 2,
                "name": "Validate Voltage Readings",
                "description": "Check if the Input Voltage is within the expected range.",
                "action": "Verify Input_Vol is between 47000mV and 57500mV. Values of 0 or exceeding 60000mV indicate a fault.",
                "expected_outcome": "Voltage readings validated",
                "cli_commands": ["show environment voltage"],
                "sample_cli_output": {
                    "healthy": """RP/0/RP0/CPU0:router#show environment voltage
Location  VOLTAGE                                  Value    Crit   Minor   Minor   Crit
          Sensor                                   (mV)     (Lo)   (Lo)    (Hi)    (Hi)
-----------------------------------------------------------------------------------------
0/FT0     Input_Vol                                54100    47000  50500   56000   57500
0/FT1     Input_Vol                                54200    47000  50500   56000   57500
0/PM0     Input_Vol                                54300    47000  50500   56000   57500
0/PM1     Input_Vol                                54150    47000  50500   56000   57500""",
                    "faulty": """RP/0/RP0/CPU0:router#show environment voltage
Location  VOLTAGE                                  Value    Crit   Minor   Minor   Crit
          Sensor                                   (mV)     (Lo)   (Lo)    (Hi)    (Hi)
-----------------------------------------------------------------------------------------
0/FT0     Input_Vol                                54100    47000  50500   56000   57500
0/FT1     Input_Vol                                0        47000  50500   56000   57500   <<< FAULT
0/PM0     Input_Vol                                54300    47000  50500   56000   57500
0/PM1     Input_Vol                                54150    47000  50500   56000   57500"""
                },
                "escalation_type": None
            },
            {
                "step": 3,
                "name": "Check Current Readings",
                "description": "Verify the Input Current is non-zero.",
                "action": "Check Input_Cur value. A value of 0 indicates no power draw, confirming hardware failure.",
                "expected_outcome": "Current readings validated",
                "cli_commands": ["show environment current"],
                "sample_cli_output": {
                    "healthy": """RP/0/RP0/CPU0:router#show environment current
Location  CURRENT                                  Value    
          Sensor                                   (mA)    
-----------------------------------------------------------------------------------------
0/FT0     Input_Cur                                2750
0/FT1     Input_Cur                                2800
0/PM0     Input_Cur                                4500
0/PM1     Input_Cur                                4520""",
                    "faulty": """RP/0/RP0/CPU0:router#show environment current
Location  CURRENT                                  Value    
          Sensor                                   (mA)    
-----------------------------------------------------------------------------------------
0/FT0     Input_Cur                                2750
0/FT1     Input_Cur                                0        <<< FAULT - No power draw
0/PM0     Input_Cur                                4500
0/PM1     Input_Cur                                4520"""
                },
                "escalation_type": None
            },
            {
                "step": 4,
                "name": "Review System Logs",
                "description": "Check for related fault messages in the system logs.",
                "action": "Review recent syslog entries for fan tray related errors.",
                "expected_outcome": "Related log entries identified",
                "cli_commands": ["show logging | include FT", "show logging | include voltage"],
                "sample_cli_output": {
                    "healthy": """RP/0/RP0/CPU0:router#show logging | include FT
RP/0/RP0/CPU0:Jan 28 10:15:23.456 UTC: envmon[245]: %PKT_INFRA-FM-6-FAULT_INFO : FT1 sensors normal""",
                    "faulty": """RP/0/RP0/CPU0:router#show logging | include FT
RP/0/RP0/CPU0:Jan 28 10:15:23.456 UTC: envmon[245]: %PKT_INFRA-FM-2-FAULT_CRITICAL : ALARM_MAJOR :voltage alarm :DECLARE :0/FT1:Input Voltage Sensor
RP/0/RP0/CPU0:Jan 28 10:15:23.458 UTC: envmon[245]: %PKT_INFRA-FM-4-FAULT_MINOR : FT1 Input_Vol sensor read failure
RP/0/RP0/CPU0:Jan 28 10:15:23.459 UTC: envmon[245]: %PKT_INFRA-FM-4-FAULT_MINOR : FT1 Input_Cur sensor read failure"""
                },
                "escalation_type": None
            },
            {
                "step": 5,
                "name": "Attempt Fan Tray Reseat",
                "description": "If conditions allow, attempt to reseat the fan tray.",
                "action": "Power down if necessary and reseat the fan tray. Monitor for fault clearance after reseat.",
                "expected_outcome": "Fault status checked after reseat",
                "cli_commands": [],
                "escalation_type": None
            },
            {
                "step": 6,
                "name": "Process RMA",
                "description": "If the Fan Tray is confirmed faulty, initiate an RMA with Cisco TAC.",
                "action": "Open an RMA case with Cisco TAC. Provide the syslog messages and CLI output as evidence.",
                "expected_outcome": "RMA is initiated for the faulty Fan Tray",
                "cli_commands": [],
                "escalation_type": "RMA"
            }
        ]
    },
    {
        "signature_id": 2,  # PSU_VOLTAGE_FAULT
        "overview": "This guide provides instructions for diagnosing and resolving Power Supply Unit voltage faults on Cisco 8000 Series routers.",
        "steps": [
            {
                "step": 1,
                "name": "Check PSU Status",
                "description": "Verify the current status of all power supply units.",
                "action": "Run show environment power and identify the affected PSU.",
                "expected_outcome": "PSU status is identified",
                "cli_commands": ["show environment power", "show environment all"],
                "sample_cli_output": {
                    "healthy": """RP/0/RP0/CPU0:router#show environment power
================================================================================
CHASSIS LEVEL POWER INFO: 0
================================================================================
   Total output power capacity (N+1)   :    9400W
   Total output power required         :    4200W
   Total power input                   :    4350W
   Total power output                  :    4180W

================================================================================
   Location     Card Type         Power     Power      Status
                                 Allocated   Used
                                 Watts       Watts
================================================================================
   0/PM0        PSU2KW-ACPI        2350      2100       OK
   0/PM1        PSU2KW-ACPI        2350      2080       OK""",
                    "faulty": """RP/0/RP0/CPU0:router#show environment power
================================================================================
CHASSIS LEVEL POWER INFO: 0
================================================================================
   Total output power capacity (N+1)   :    4700W   <<< Reduced capacity
   Total output power required         :    4200W
   Total power input                   :    2175W
   Total power output                  :    2100W

================================================================================
   Location     Card Type         Power     Power      Status
                                 Allocated   Used
                                 Watts       Watts
================================================================================
   0/PM0        PSU2KW-ACPI        2350      2100       OK
   0/PM1        PSU2KW-ACPI        2350      -          FAULT   <<< PSU FAULT"""
                },
                "escalation_type": None
            },
            {
                "step": 2,
                "name": "Verify Input Power",
                "description": "Check if input power to the PSU is within specifications.",
                "action": "Verify AC input voltage is between 200-240V for high-line or 100-127V for low-line.",
                "expected_outcome": "Input power verified",
                "cli_commands": ["show environment power detail"],
                "sample_cli_output": {
                    "healthy": """RP/0/RP0/CPU0:router#show environment power detail
Power Module 0/PM0:
  Module State            : OK
  Input Voltage (AC)      : 220V
  Input Current (AC)      : 9.8A
  Input Frequency         : 60Hz
  Output Voltage (DC)     : 54.1V
  Output Current (DC)     : 38.8A
  Temperature             : 42C

Power Module 0/PM1:
  Module State            : OK
  Input Voltage (AC)      : 220V
  Input Current (AC)      : 9.7A
  Input Frequency         : 60Hz
  Output Voltage (DC)     : 54.2V
  Output Current (DC)     : 38.4A
  Temperature             : 41C""",
                    "faulty": """RP/0/RP0/CPU0:router#show environment power detail
Power Module 0/PM0:
  Module State            : OK
  Input Voltage (AC)      : 220V
  Input Current (AC)      : 9.8A
  Input Frequency         : 60Hz
  Output Voltage (DC)     : 54.1V
  Output Current (DC)     : 38.8A
  Temperature             : 42C

Power Module 0/PM1:
  Module State            : FAULT
  Input Voltage (AC)      : 0V         <<< No input
  Input Current (AC)      : 0A
  Input Frequency         : 0Hz
  Output Voltage (DC)     : 0V
  Output Current (DC)     : 0A
  Temperature             : N/A"""
                },
                "escalation_type": None
            },
            {
                "step": 3,
                "name": "Check for Redundancy",
                "description": "Verify if redundant PSU is available and operational.",
                "action": "Ensure system has N+1 power redundancy before any maintenance.",
                "expected_outcome": "Redundancy status confirmed",
                "cli_commands": ["show platform"],
                "escalation_type": None
            },
            {
                "step": 4,
                "name": "Process RMA for Faulty PSU",
                "description": "If PSU is confirmed faulty, initiate replacement.",
                "action": "Open RMA case and schedule hot-swap replacement.",
                "expected_outcome": "RMA initiated",
                "cli_commands": [],
                "escalation_type": "RMA"
            }
        ]
    },
    {
        "signature_id": 4,  # OPTICS_RX_POWER_LOW
        "overview": "This guide provides step-by-step instructions for diagnosing and resolving low optical receive power issues on Cisco 8000 Series interfaces.",
        "steps": [
            {
                "step": 1,
                "name": "Check DOM Values",
                "description": "Retrieve Digital Optical Monitoring values for the affected interface.",
                "action": "Run show controllers optics command to check current Rx power levels against thresholds.",
                "expected_outcome": "DOM values collected and analyzed",
                "cli_commands": ["show controllers optics HundredGigE0/0/0/0"],
                "sample_cli_output": {
                    "healthy": """RP/0/RP0/CPU0:router#show controllers optics HundredGigE0/0/0/0
Controller State: Up
Transport Admin State: In Service
Laser State: On

         Alarm Status:
         -------------
         Detected Alarms: None

         Laser Bias Current = 35.0 mA
         Actual TX Power = -1.50 dBm
         RX Power = -2.30 dBm

         Performance Monitoring: Enable

         THRESHOLD VALUES
         ----------------
                             Alarm     Warning
                             High      High       Low        Low
         Rx Power Threshold(dBm)      5.0        2.0       -10.0      -14.0
         Tx Power Threshold(dBm)      3.0        0.0        -8.0      -12.0""",
                    "faulty": """RP/0/RP0/CPU0:router#show controllers optics HundredGigE0/0/0/0
Controller State: Up
Transport Admin State: In Service
Laser State: On

         Alarm Status:
         -------------
         Detected Alarms: 
             LOW-RX-PWR     <<< LOW POWER ALARM

         Laser Bias Current = 35.2 mA
         Actual TX Power = -1.48 dBm
         RX Power = -15.80 dBm   <<< BELOW CRITICAL THRESHOLD

         Performance Monitoring: Enable

         THRESHOLD VALUES
         ----------------
                             Alarm     Warning
                             High      High       Low        Low
         Rx Power Threshold(dBm)      5.0        2.0       -10.0      -14.0
         Tx Power Threshold(dBm)      3.0        0.0        -8.0      -12.0"""
                },
                "escalation_type": None
            },
            {
                "step": 2,
                "name": "Check Interface Counters",
                "description": "Review interface error counters for CRC or framing errors.",
                "action": "Look for increasing error counters which may indicate fiber or connector issues.",
                "expected_outcome": "Error counters analyzed",
                "cli_commands": ["show interfaces HundredGigE0/0/0/0"],
                "sample_cli_output": {
                    "healthy": """HundredGigE0/0/0/0 is up, line protocol is up 
  Interface state transitions: 1
  Hardware is HundredGigE, address is 1234.5678.9abc
  Internet address is 10.1.1.1/30
  MTU 9216 bytes, BW 100000000 Kbit
     reliability 255/255, txload 1/255, rxload 1/255
  Full-duplex, 100000Mb/s
  
  5 minute input rate 1000 bits/sec, 2 packets/sec
  5 minute output rate 1000 bits/sec, 2 packets/sec
     123456 packets input, 12345678 bytes
        0 input errors, 0 CRC, 0 frame
     123456 packets output, 12345678 bytes
        0 output errors, 0 underruns""",
                    "faulty": """HundredGigE0/0/0/0 is up, line protocol is up 
  Interface state transitions: 47   <<< HIGH FLAP COUNT
  Hardware is HundredGigE, address is 1234.5678.9abc
  Internet address is 10.1.1.1/30
  MTU 9216 bytes, BW 100000000 Kbit
     reliability 240/255, txload 1/255, rxload 1/255  <<< DEGRADED
  Full-duplex, 100000Mb/s
  
  5 minute input rate 500 bits/sec, 1 packets/sec
  5 minute output rate 1000 bits/sec, 2 packets/sec
     123456 packets input, 12345678 bytes
        4523 input errors, 4501 CRC, 22 frame    <<< HIGH ERRORS
     123456 packets output, 12345678 bytes
        0 output errors, 0 underruns"""
                },
                "escalation_type": None
            },
            {
                "step": 3,
                "name": "Clean Fiber Connectors",
                "description": "Clean the fiber connectors on both ends of the link.",
                "action": "Use appropriate fiber cleaning tools to clean LC/MPO connectors.",
                "expected_outcome": "Fiber connectors cleaned",
                "cli_commands": [],
                "escalation_type": None
            },
            {
                "step": 4,
                "name": "Replace Optics if Faulty",
                "description": "If cleaning does not resolve the issue, replace the optical transceiver.",
                "action": "Replace the QSFP28/QSFP-DD transceiver and monitor DOM values.",
                "expected_outcome": "Optics replaced and verified",
                "cli_commands": ["show controllers optics HundredGigE0/0/0/0"],
                "escalation_type": "RMA"
            }
        ]
    }
]

# ============================================================================
# REPAIR WORKFLOWS - Machine-readable automation from PRD
# ============================================================================
REPAIR_WORKFLOWS = [
    {
        "signature_id": 1,  # FAN_TRAY_THERMAL_FAULT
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
                "description": "Fan tray module number extracted from the fault signature"
            }
        ],
        "steps": [
            {
                "step_id": "step_1",
                "name": "identify_faulted_fan_tray",
                "description": "Validate that the target Fan Tray is experiencing issues by checking the environment status.",
                "validation": {
                    "eval_cli": {
                        "commands": ["show environment all location 0/FT{{ fan_tray_id }}"],
                        "pattern": "(Input_Vol|Input_Cur|Power Used)[\\s]+[-]",
                        "outputs": [
                            {"name": "has_dash_values", "source": "{{ result.matched }}", "type": "boolean"}
                        ]
                    }
                },
                "action_select": [
                    {
                        "action_id": "1",
                        "name": "sensor_failure_detected",
                        "description": "Dash values detected - sensor read failure confirmed",
                        "conditions": [{"condition": "has_dash_values == True"}],
                        "action_groups": [{"actions": [{"goto": {"step_id": "step_4"}}]}]
                    },
                    {
                        "action_id": "2",
                        "name": "no_sensor_failure",
                        "description": "No dash values - proceed to voltage validation",
                        "conditions": [{"condition": "has_dash_values == False"}],
                        "action_groups": [{"actions": [{"goto": {"step_id": "step_2"}}]}]
                    }
                ]
            },
            {
                "step_id": "step_2",
                "name": "validate_voltage",
                "description": "Check voltage readings are within acceptable range (47000-57500mV).",
                "validation": {
                    "eval_cli": {
                        "commands": ["show environment voltage | begin 0/FT{{ fan_tray_id }}"],
                        "pattern": "Input_Vol\\s+(\\d+)",
                        "outputs": [
                            {"name": "input_voltage", "source": "{{ result.group(1) }}", "type": "integer"}
                        ]
                    }
                },
                "action_select": [
                    {
                        "action_id": "1",
                        "name": "voltage_out_of_range",
                        "description": "Voltage is out of acceptable range",
                        "conditions": [{"condition": "input_voltage < 47000 or input_voltage > 57500"}],
                        "action_groups": [{"actions": [{"goto": {"step_id": "step_4"}}]}]
                    },
                    {
                        "action_id": "2",
                        "name": "voltage_ok",
                        "description": "Voltage within range - check current",
                        "conditions": [{"condition": "input_voltage >= 47000 and input_voltage <= 57500"}],
                        "action_groups": [{"actions": [{"goto": {"step_id": "step_3"}}]}]
                    }
                ]
            },
            {
                "step_id": "step_3",
                "name": "validate_current",
                "description": "Verify input current is non-zero.",
                "validation": {
                    "eval_cli": {
                        "commands": ["show environment current | begin 0/FT{{ fan_tray_id }}"],
                        "pattern": "Input_Cur\\s+(\\d+)",
                        "outputs": [
                            {"name": "input_current", "source": "{{ result.group(1) }}", "type": "integer"}
                        ]
                    }
                },
                "action_select": [
                    {
                        "action_id": "1",
                        "name": "no_current",
                        "description": "No current draw - hardware failure",
                        "conditions": [{"condition": "input_current == 0"}],
                        "action_groups": [{"actions": [{"goto": {"step_id": "step_4"}}]}]
                    },
                    {
                        "action_id": "2",
                        "name": "current_ok",
                        "description": "Current is normal - intermittent issue",
                        "conditions": [{"condition": "input_current > 0"}],
                        "action_groups": [{"actions": [{"log": {"message": "Fan tray appears healthy, monitoring recommended"}}]}]
                    }
                ]
            },
            {
                "step_id": "step_4",
                "name": "process_rma",
                "description": "Fan Tray confirmed faulty. Collect diagnostic data and initiate RMA.",
                "validation": {
                    "eval_cli": {
                        "commands": [
                            "show environment all location 0/FT{{ fan_tray_id }}",
                            "show logging | include FT{{ fan_tray_id }}"
                        ],
                        "pattern": ".*",
                        "outputs": [
                            {"name": "diagnostic_output", "source": "{{ result.output }}", "type": "string"}
                        ]
                    }
                },
                "action_select": [
                    {
                        "action_id": "1",
                        "name": "initiate_rma",
                        "description": "Initiate RMA for the faulty Fan Tray",
                        "conditions": [{"condition": "default"}],
                        "action_groups": [
                            {
                                "actions": [
                                    {
                                        "escalate": {
                                            "type": "rma",
                                            "message": "Fan Tray 0/FT{{ fan_tray_id }} has been confirmed faulty. RMA is required for replacement.",
                                            "component": "0/FT{{ fan_tray_id }}",
                                            "data": {
                                                "fan_tray_id": "{{ fan_tray_id }}",
                                                "diagnostic_output": "{{ diagnostic_output }}"
                                            }
                                        }
                                    }
                                ]
                            }
                        ]
                    }
                ]
            }
        ]
    },
    {
        "signature_id": 4,  # OPTICS_RX_POWER_LOW
        "metadata": {
            "name": "OPTICS_LOW_POWER_REPAIR",
            "description": "Automated repair workflow for low optical receive power. Validates optics status, checks DOM values, and determines corrective action.",
            "version": "1.0.0"
        },
        "inputs": [
            {
                "name": "interface_name",
                "source": "{{ alert_vars.interface }}",
                "type": "string",
                "description": "Interface name with low optical power"
            },
            {
                "name": "rx_power_dbm",
                "source": "{{ alert_vars.rx_power_dbm }}",
                "type": "float",
                "description": "Current Rx power in dBm"
            }
        ],
        "steps": [
            {
                "step_id": "step_1",
                "name": "check_dom_values",
                "description": "Retrieve Digital Optical Monitoring values for the affected interface.",
                "validation": {
                    "eval_cli": {
                        "commands": ["show controllers optics {{ interface_name }}"],
                        "pattern": "RX Power = (-?\\d+\\.\\d+)\\s*dBm",
                        "outputs": [
                            {"name": "current_rx_power", "source": "{{ result.group(1) }}", "type": "float"}
                        ]
                    }
                },
                "action_select": [
                    {
                        "action_id": "1",
                        "name": "critical_low_power",
                        "description": "Rx power below critical threshold (-14 dBm)",
                        "conditions": [{"condition": "current_rx_power < -14.0"}],
                        "action_groups": [{"actions": [{"goto": {"step_id": "step_3"}}]}]
                    },
                    {
                        "action_id": "2",
                        "name": "warning_low_power",
                        "description": "Rx power below warning but above critical",
                        "conditions": [{"condition": "current_rx_power >= -14.0 and current_rx_power < -10.0"}],
                        "action_groups": [{"actions": [{"goto": {"step_id": "step_2"}}]}]
                    }
                ]
            },
            {
                "step_id": "step_2",
                "name": "check_fiber_connectivity",
                "description": "Verify fiber connectivity and check for CRC errors.",
                "validation": {
                    "eval_cli": {
                        "commands": ["show interfaces {{ interface_name }} | include CRC"],
                        "pattern": "(\\d+) CRC",
                        "outputs": [
                            {"name": "crc_errors", "source": "{{ result.group(1) }}", "type": "integer"}
                        ]
                    }
                },
                "action_select": [
                    {
                        "action_id": "1",
                        "name": "high_crc_errors",
                        "description": "High CRC errors indicate fiber or optics issue",
                        "conditions": [{"condition": "crc_errors > 100"}],
                        "action_groups": [{"actions": [{"goto": {"step_id": "step_3"}}]}]
                    },
                    {
                        "action_id": "2",
                        "name": "monitoring",
                        "description": "Low CRC - continue monitoring",
                        "conditions": [{"condition": "crc_errors <= 100"}],
                        "action_groups": [{"actions": [{"log": {"message": "Interface {{ interface_name }} - monitoring recommended"}}]}]
                    }
                ]
            },
            {
                "step_id": "step_3",
                "name": "escalate_optics_replacement",
                "description": "Escalate for optics cleaning or replacement.",
                "validation": {
                    "eval_cli": {
                        "commands": ["show controllers optics {{ interface_name }}"],
                        "pattern": ".*",
                        "outputs": [
                            {"name": "optics_details", "source": "{{ result.output }}", "type": "string"}
                        ]
                    }
                },
                "action_select": [
                    {
                        "action_id": "1",
                        "name": "escalate",
                        "description": "Create ticket for optics maintenance",
                        "conditions": [{"condition": "default"}],
                        "action_groups": [
                            {
                                "actions": [
                                    {
                                        "escalate": {
                                            "type": "maintenance",
                                            "message": "Interface {{ interface_name }} requires optics maintenance. Clean connectors and replace if issue persists.",
                                            "component": "{{ interface_name }}",
                                            "data": {
                                                "rx_power_dbm": "{{ current_rx_power }}",
                                                "optics_details": "{{ optics_details }}"
                                            }
                                        }
                                    }
                                ]
                            }
                        ]
                    }
                ]
            }
        ]
    }
]

# ============================================================================
# HEALTH RULES - Enhanced with complete telemetry paths
# ============================================================================
HEALTH_RULES = [
    {
        "name": "CPU_HIGH_UTILIZATION",
        "description": "Monitor CPU utilization across route processors and linecards. High CPU can impact control plane operations and routing protocol convergence.",
        "category": "CPU",
        "metric_type": "utilization",
        "data_source": "telemetry",
        "warning_threshold": 75.0,
        "critical_threshold": 90.0,
        "threshold_operator": ">=",
        "threshold_unit": "%",
        "evaluation_interval": 60,
        "evaluation_window": 300,
        "aggregation_method": "avg",
        "telemetry_paths": [
            "Cisco-IOS-XR-wdsysmon-fd-oper:system-monitoring/cpu-utilization",
            "openconfig-system:system/cpus/cpu/state/total/instant"
        ],
        "cli_commands": ["show processes cpu", "show processes cpu location all"],
        "product_ids": ["8808-SYS", "8818-SYS"],
        "tags": ["performance", "baseline", "critical"]
    },
    {
        "name": "MEMORY_UTILIZATION_HIGH",
        "description": "Monitor memory utilization to prevent out-of-memory conditions that could cause process crashes or system instability.",
        "category": "MEMORY",
        "metric_type": "utilization",
        "data_source": "telemetry",
        "warning_threshold": 80.0,
        "critical_threshold": 95.0,
        "threshold_operator": ">=",
        "threshold_unit": "%",
        "evaluation_interval": 60,
        "evaluation_window": 300,
        "aggregation_method": "avg",
        "telemetry_paths": [
            "Cisco-IOS-XR-nto-misc-oper:memory-summary/nodes/node/summary",
            "openconfig-system:system/memory/state/used"
        ],
        "cli_commands": ["show memory summary", "show memory summary location all"],
        "product_ids": ["8808-SYS", "8818-SYS"],
        "tags": ["performance", "memory", "stability"]
    },
    {
        "name": "INTERFACE_ERROR_RATE",
        "description": "Monitor interface error rates including CRC, input/output errors. Elevated errors indicate physical layer or hardware issues.",
        "category": "INTERFACE",
        "metric_type": "errors",
        "data_source": "telemetry",
        "warning_threshold": 10.0,
        "critical_threshold": 100.0,
        "threshold_operator": ">=",
        "threshold_unit": "count/min",
        "evaluation_interval": 60,
        "evaluation_window": 300,
        "aggregation_method": "sum",
        "telemetry_paths": [
            "Cisco-IOS-XR-infra-statsd-oper:infra-statistics/interfaces/interface/latest/generic-counters",
            "openconfig-interfaces:interfaces/interface/state/counters/in-errors",
            "openconfig-interfaces:interfaces/interface/state/counters/out-errors"
        ],
        "cli_commands": ["show interfaces", "show interfaces counters errors"],
        "product_ids": ["8808-SYS", "8818-SYS", "NCS-5500"],
        "tags": ["interface", "errors", "physical"]
    },
    {
        "name": "OPTICS_RX_POWER_DEGRADED",
        "description": "Monitor optical transceiver receive power levels. Degraded power levels can indicate fiber issues, dirty connectors, or failing transceivers.",
        "category": "OPTICS",
        "metric_type": "power",
        "data_source": "telemetry",
        "warning_threshold": -10.0,
        "critical_threshold": -14.0,
        "threshold_operator": "<=",
        "threshold_unit": "dBm",
        "evaluation_interval": 300,
        "evaluation_window": 600,
        "aggregation_method": "min",
        "telemetry_paths": [
            "Cisco-IOS-XR-controller-optics-oper:optics-oper/optics-ports/optics-port/optics-info/rx-power",
            "openconfig-platform:components/component/optical-channel/state/input-power/instant"
        ],
        "cli_commands": ["show controllers optics", "show controllers optics summary"],
        "product_ids": ["8808-SYS", "8818-SYS", "NCS-5500"],
        "tags": ["optics", "fiber", "transceiver"]
    },
    {
        "name": "CHASSIS_TEMPERATURE_HIGH",
        "description": "Monitor chassis and component temperatures. Elevated temperatures can cause thermal throttling or hardware damage.",
        "category": "TEMPERATURE",
        "metric_type": "temperature",
        "data_source": "snmp",
        "warning_threshold": 65.0,
        "critical_threshold": 75.0,
        "threshold_operator": ">=",
        "threshold_unit": "C",
        "evaluation_interval": 60,
        "evaluation_window": 180,
        "aggregation_method": "max",
        "oid_paths": [
            "1.3.6.1.4.1.9.9.91.1.1.1.1.4",
            "1.3.6.1.4.1.9.9.13.1.3.1.3"
        ],
        "telemetry_paths": [
            "Cisco-IOS-XR-invmgr-oper:inventory/entities/entity/attributes/env-sensor-info/temperature"
        ],
        "cli_commands": ["show environment temperatures", "show environment all"],
        "product_ids": ["8808-SYS", "8818-SYS"],
        "tags": ["thermal", "environment", "hardware"]
    },
    {
        "name": "BGP_SESSION_FLAP",
        "description": "Detect BGP session instability through frequent state changes. Session flaps impact routing convergence and network stability.",
        "category": "BGP",
        "metric_type": "state",
        "data_source": "syslog",
        "warning_threshold": 2.0,
        "critical_threshold": 5.0,
        "threshold_operator": ">=",
        "threshold_unit": "count",
        "evaluation_interval": 300,
        "evaluation_window": 600,
        "aggregation_method": "count",
        "telemetry_paths": [
            "Cisco-IOS-XR-ipv4-bgp-oper:bgp/instances/instance/instance-active/default-vrf/neighbors/neighbor/state",
            "openconfig-bgp:bgp/neighbors/neighbor/state/session-state"
        ],
        "cli_commands": ["show bgp summary", "show bgp neighbors"],
        "product_ids": ["8808-SYS", "8818-SYS", "ASR-9000"],
        "tags": ["bgp", "routing", "stability"]
    }
]

# ============================================================================
# CLI COLLECTIONS - With Parsers (PRD Gap #3)
# ============================================================================
CLI_COLLECTIONS = [
    {
        "name": "XR_Health_Baseline",
        "description": "Comprehensive health baseline collection for Cisco 8000 Series running IOS-XR. Collects CPU, memory, interface, and environmental data.",
        "category": "health",
        "platform": "IOS-XR",
        "commands": [
            {"command": "show processes cpu", "description": "CPU utilization by process", "timeout": 30, "privileged": False, "parser_id": "cpu_parser"},
            {"command": "show memory summary", "description": "Memory utilization summary", "timeout": 30, "privileged": False, "parser_id": "memory_parser"},
            {"command": "show platform", "description": "Platform hardware status", "timeout": 30, "privileged": False},
            {"command": "show environment all", "description": "Environmental sensors status", "timeout": 60, "privileged": False, "parser_id": "env_parser"},
            {"command": "show interfaces summary", "description": "Interface summary status", "timeout": 30, "privileged": False},
            {"command": "show logging last 100", "description": "Recent system logs", "timeout": 30, "privileged": False}
        ],
        "parsers": [
            {
                "parser_id": "cpu_parser",
                "name": "CPU Utilization Parser",
                "pattern_type": "regex",
                "fields": [
                    {"name": "cpu_1min", "pattern": "CPU utilization for one minute:\\s+(\\d+)%", "type": "integer", "description": "1-minute CPU average"},
                    {"name": "cpu_5min", "pattern": "CPU utilization for five minutes:\\s+(\\d+)%", "type": "integer", "description": "5-minute CPU average"},
                    {"name": "cpu_15min", "pattern": "CPU utilization for fifteen minutes:\\s+(\\d+)%", "type": "integer", "description": "15-minute CPU average"}
                ]
            },
            {
                "parser_id": "memory_parser",
                "name": "Memory Utilization Parser",
                "pattern_type": "regex",
                "fields": [
                    {"name": "physical_memory", "pattern": "Physical Memory:\\s+(\\d+)K total", "type": "integer", "description": "Total physical memory in KB"},
                    {"name": "memory_used", "pattern": "(\\d+)K used", "type": "integer", "description": "Used memory in KB"},
                    {"name": "memory_free", "pattern": "(\\d+)K free", "type": "integer", "description": "Free memory in KB"}
                ]
            },
            {
                "parser_id": "env_parser",
                "name": "Environment Parser",
                "pattern_type": "regex",
                "fields": [
                    {"name": "location", "pattern": "^(\\d+/\\S+)\\s+", "type": "string", "description": "Component location"},
                    {"name": "voltage_mv", "pattern": "Input_Vol\\s+(\\d+|-)", "type": "string", "description": "Input voltage in mV"},
                    {"name": "current_ma", "pattern": "Input_Cur\\s+(\\d+|-)", "type": "string", "description": "Input current in mA"},
                    {"name": "status", "pattern": "Status:\\s+(\\S+)", "type": "string", "description": "Component status"}
                ]
            }
        ],
        "collection_interval": 300,
        "product_ids": ["8808-SYS", "8818-SYS"],
        "tags": ["baseline", "health", "daily"]
    },
    {
        "name": "XR_Optics_Diagnostics",
        "description": "Optical transceiver diagnostics collection including DOM values, power levels, and temperature readings.",
        "category": "troubleshooting",
        "platform": "IOS-XR",
        "commands": [
            {"command": "show controllers optics", "description": "Optics controller details", "timeout": 60, "privileged": False, "parser_id": "optics_dom_parser"},
            {"command": "show controllers coherentDSP", "description": "Coherent DSP status", "timeout": 60, "privileged": False},
            {"command": "show interfaces HundredGigE brief", "description": "100G interface status", "timeout": 30, "privileged": False},
            {"command": "show inventory", "description": "Hardware inventory", "timeout": 30, "privileged": False, "parser_id": "inventory_parser"}
        ],
        "parsers": [
            {
                "parser_id": "optics_dom_parser",
                "name": "Optics DOM Parser",
                "pattern_type": "regex",
                "fields": [
                    {"name": "interface", "pattern": "Controller:\\s+(\\S+)", "type": "string", "description": "Interface name"},
                    {"name": "rx_power_dbm", "pattern": "RX Power\\s+=\\s+(-?\\d+\\.\\d+)\\s*dBm", "type": "float", "description": "Receive power in dBm"},
                    {"name": "tx_power_dbm", "pattern": "TX Power\\s+=\\s+(-?\\d+\\.\\d+)\\s*dBm", "type": "float", "description": "Transmit power in dBm"},
                    {"name": "laser_bias_ma", "pattern": "Laser Bias Current\\s+=\\s+(\\d+\\.\\d+)\\s*mA", "type": "float", "description": "Laser bias current in mA"},
                    {"name": "temperature_c", "pattern": "Module Temperature\\s+=\\s+(\\d+\\.\\d+)\\s*C", "type": "float", "description": "Module temperature"}
                ]
            },
            {
                "parser_id": "inventory_parser",
                "name": "Inventory Parser",
                "pattern_type": "regex",
                "fields": [
                    {"name": "name", "pattern": "NAME:\\s+\"([^\"]+)\"", "type": "string", "description": "Component name"},
                    {"name": "description", "pattern": "DESCR:\\s+\"([^\"]+)\"", "type": "string", "description": "Component description"},
                    {"name": "pid", "pattern": "PID:\\s+(\\S+)", "type": "string", "description": "Product ID"},
                    {"name": "serial", "pattern": "SN:\\s+(\\S+)", "type": "string", "description": "Serial number"}
                ]
            }
        ],
        "collection_interval": None,
        "product_ids": ["8808-SYS", "8818-SYS", "NCS-5500"],
        "tags": ["optics", "troubleshooting", "dom"]
    },
    {
        "name": "XR_Routing_Health",
        "description": "Routing protocol health collection for BGP, OSPF, and ISIS. Monitors neighbor states and route counts.",
        "category": "health",
        "platform": "IOS-XR",
        "commands": [
            {"command": "show bgp summary", "description": "BGP neighbor summary", "timeout": 30, "privileged": False, "parser_id": "bgp_summary_parser"},
            {"command": "show bgp neighbors", "description": "BGP neighbor details", "timeout": 60, "privileged": False},
            {"command": "show ospf neighbor", "description": "OSPF neighbor states", "timeout": 30, "privileged": False, "parser_id": "ospf_neighbor_parser"},
            {"command": "show isis neighbors", "description": "ISIS neighbor states", "timeout": 30, "privileged": False},
            {"command": "show route summary", "description": "Routing table summary", "timeout": 30, "privileged": False}
        ],
        "parsers": [
            {
                "parser_id": "bgp_summary_parser",
                "name": "BGP Summary Parser",
                "pattern_type": "regex",
                "fields": [
                    {"name": "neighbor_ip", "pattern": "^(\\d+\\.\\d+\\.\\d+\\.\\d+)\\s+", "type": "string", "description": "Neighbor IP address"},
                    {"name": "as_number", "pattern": "\\d+\\.\\d+\\.\\d+\\.\\d+\\s+(\\d+)", "type": "integer", "description": "Remote AS number"},
                    {"name": "state_pfxrcd", "pattern": "\\s+(\\d+|Active|Idle|Connect)", "type": "string", "description": "State or prefixes received"},
                    {"name": "updown_time", "pattern": "\\d+\\s+(\\S+)\\s+\\d+", "type": "string", "description": "Up/down time"}
                ]
            },
            {
                "parser_id": "ospf_neighbor_parser",
                "name": "OSPF Neighbor Parser",
                "pattern_type": "regex",
                "fields": [
                    {"name": "neighbor_id", "pattern": "Neighbor\\s+(\\d+\\.\\d+\\.\\d+\\.\\d+)", "type": "string", "description": "OSPF neighbor router ID"},
                    {"name": "state", "pattern": "State is\\s+(\\S+)", "type": "string", "description": "Neighbor state"},
                    {"name": "interface", "pattern": "in the\\s+(\\S+)\\s+area", "type": "string", "description": "Interface name"}
                ]
            }
        ],
        "collection_interval": 60,
        "product_ids": ["8808-SYS", "8818-SYS", "ASR-9000"],
        "tags": ["routing", "bgp", "health"]
    },
    {
        "name": "SONiC_S1_SDK_Collection",
        "description": "SiliconOne SDK data collection for SONiC environments. Collects low-level ASIC diagnostics using S1-CLI wrappers.",
        "category": "troubleshooting",
        "platform": "GENERIC",
        "commands": [
            {"command": "s1_sdk_wrapper --counters", "description": "S1 ASIC counters", "timeout": 60, "privileged": True, "parser_id": "s1_counters_parser"},
            {"command": "s1_sdk_wrapper --serdes", "description": "SerDes status", "timeout": 60, "privileged": True, "parser_id": "s1_serdes_parser"},
            {"command": "s1_sdk_wrapper --memory", "description": "ASIC memory diagnostics", "timeout": 60, "privileged": True},
            {"command": "show platform summary", "description": "SONiC platform status", "timeout": 30, "privileged": False}
        ],
        "parsers": [
            {
                "parser_id": "s1_counters_parser",
                "name": "S1 SDK Counters Parser",
                "pattern_type": "regex",
                "fields": [
                    {"name": "port", "pattern": "Port:\\s+(\\S+)", "type": "string", "description": "Port identifier"},
                    {"name": "rx_packets", "pattern": "RX_PACKETS:\\s+(\\d+)", "type": "integer", "description": "Received packets"},
                    {"name": "tx_packets", "pattern": "TX_PACKETS:\\s+(\\d+)", "type": "integer", "description": "Transmitted packets"},
                    {"name": "rx_errors", "pattern": "RX_ERRORS:\\s+(\\d+)", "type": "integer", "description": "Receive errors"},
                    {"name": "tx_errors", "pattern": "TX_ERRORS:\\s+(\\d+)", "type": "integer", "description": "Transmit errors"}
                ]
            },
            {
                "parser_id": "s1_serdes_parser",
                "name": "S1 SDK SerDes Parser",
                "pattern_type": "regex",
                "fields": [
                    {"name": "lane", "pattern": "Lane:\\s+(\\d+)", "type": "integer", "description": "SerDes lane number"},
                    {"name": "signal_detect", "pattern": "Signal Detect:\\s+(\\S+)", "type": "boolean", "description": "Signal detection status"},
                    {"name": "pcs_lock", "pattern": "PCS Lock:\\s+(\\S+)", "type": "boolean", "description": "PCS lock status"},
                    {"name": "ber", "pattern": "BER:\\s+(\\S+)", "type": "string", "description": "Bit error rate"}
                ]
            }
        ],
        "collection_interval": None,
        "product_ids": ["8808-SYS"],
        "min_software_version": "SONiC.202311",
        "tags": ["sonic", "sdk", "asic", "silicon-one"]
    },
    {
        "name": "XR_Inventory_Collection",
        "description": "Hardware inventory and lifecycle data collection for asset management and compliance.",
        "category": "inventory",
        "platform": "IOS-XR",
        "commands": [
            {"command": "show inventory", "description": "Full hardware inventory", "timeout": 60, "privileged": False, "parser_id": "inventory_full_parser"},
            {"command": "show version", "description": "Software version details", "timeout": 30, "privileged": False, "parser_id": "version_parser"},
            {"command": "show license all", "description": "License information", "timeout": 30, "privileged": False},
            {"command": "admin show environment fans", "description": "Fan tray details", "timeout": 30, "privileged": True}
        ],
        "parsers": [
            {
                "parser_id": "inventory_full_parser",
                "name": "Full Inventory Parser",
                "pattern_type": "regex",
                "fields": [
                    {"name": "name", "pattern": "NAME:\\s+\"([^\"]+)\"", "type": "string", "description": "Component name"},
                    {"name": "description", "pattern": "DESCR:\\s+\"([^\"]+)\"", "type": "string", "description": "Description"},
                    {"name": "pid", "pattern": "PID:\\s+(\\S+)", "type": "string", "description": "Product ID"},
                    {"name": "vid", "pattern": "VID:\\s+(\\S+)", "type": "string", "description": "Version ID"},
                    {"name": "serial", "pattern": "SN:\\s+(\\S+)", "type": "string", "description": "Serial number"}
                ]
            },
            {
                "parser_id": "version_parser",
                "name": "Version Parser",
                "pattern_type": "regex",
                "fields": [
                    {"name": "software_version", "pattern": "Version\\s+:\\s+(\\S+)", "type": "string", "description": "IOS-XR version"},
                    {"name": "uptime", "pattern": "uptime is\\s+(.+)", "type": "string", "description": "System uptime"},
                    {"name": "hostname", "pattern": "^(\\S+)\\s+uptime", "type": "string", "description": "Device hostname"}
                ]
            }
        ],
        "collection_interval": 86400,
        "product_ids": ["8808-SYS", "8818-SYS", "NCS-5500", "ASR-9000"],
        "tags": ["inventory", "compliance", "lifecycle"]
    }
]

# ============================================================================
# DATA SOURCES - Operational Data Framework from PRD
# ============================================================================
DATA_SOURCES = [
    {
        "name": "core-rtr-01",
        "description": "Core router in DC-West fabric - Primary spine",
        "source_type": "device",
        "protocol": "ssh",
        "host": "10.1.100.1",
        "port": 22,
        "credential_id": "vault://network/dc-west-creds",
        "health_check_enabled": True,
        "health_check_interval": 60,
        "device_group": "dc-west-spine",
        "tags": ["production", "tier-1", "spine"]
    },
    {
        "name": "core-rtr-02",
        "description": "Core router in DC-West fabric - Secondary spine",
        "source_type": "device",
        "protocol": "ssh",
        "host": "10.1.100.2",
        "port": 22,
        "credential_id": "vault://network/dc-west-creds",
        "health_check_enabled": True,
        "health_check_interval": 60,
        "device_group": "dc-west-spine",
        "tags": ["production", "tier-1", "spine"]
    },
    {
        "name": "leaf-rtr-01",
        "description": "Leaf router in DC-West AI cluster",
        "source_type": "device",
        "protocol": "gnmi",
        "host": "10.1.101.1",
        "port": 57400,
        "credential_id": "vault://network/dc-west-creds",
        "health_check_enabled": True,
        "health_check_interval": 30,
        "device_group": "dc-west-leaf",
        "tags": ["production", "ai-cluster", "leaf"]
    },
    {
        "name": "telemetry-collector-west",
        "description": "Streaming telemetry collector for DC-West",
        "source_type": "collector",
        "protocol": "grpc",
        "host": "10.1.200.10",
        "port": 57500,
        "credential_id": "vault://collectors/telemetry-creds",
        "health_check_enabled": True,
        "health_check_interval": 30,
        "device_group": "collectors",
        "tags": ["telemetry", "collector", "grpc"]
    },
    {
        "name": "csone-api",
        "description": "Cisco Support API for SR/RMA data integration",
        "source_type": "api",
        "protocol": "rest",
        "host": "api.cisco.com",
        "port": 443,
        "credential_id": "vault://cisco/support-api-key",
        "health_check_enabled": True,
        "health_check_interval": 300,
        "device_group": "external-apis",
        "tags": ["cisco", "api", "support"]
    },
    {
        "name": "mimir-lifecycle-api",
        "description": "Mimir API for product lifecycle and EoX data",
        "source_type": "api",
        "protocol": "rest",
        "host": "mimir.cisco.com",
        "port": 443,
        "credential_id": "vault://cisco/mimir-api-key",
        "health_check_enabled": True,
        "health_check_interval": 3600,
        "device_group": "external-apis",
        "tags": ["cisco", "lifecycle", "eox"]
    }
]


async def clear_existing_data():
    """Clear existing demo data."""
    async with httpx.AsyncClient(timeout=30.0) as client:
        print("\nClearing existing data...")
        
        # Get and delete existing items
        for endpoint in ['signatures', 'remediation', 'workflows', 'health-rules', 'cli-collections', 'data-sources']:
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


async def seed_data():
    """Seed all enhanced demo data via API calls."""
    async with httpx.AsyncClient(timeout=30.0) as client:
        print("=" * 60)
        print("ODIS Enhanced Demo Data Seeder v2")
        print("Addresses PRD gaps: Clear Events, Sample CLI Output, Parsers")
        print("=" * 60)
        
        await clear_existing_data()
        
        # Seed Fault Signatures with clear events
        print("\n[1/6] Creating Fault Signatures (with clear events)...")
        sig_ids = {}
        for sig in FAULT_SIGNATURES:
            try:
                resp = await client.post(f"{BASE_URL}/signatures/", json=sig)
                if resp.status_code == 201:
                    data = resp.json()
                    sig_ids[sig['name']] = data["id"]
                    has_clear = any(
                        c.get('event', {}).get('clear_event') 
                        for c in sig['conditions']
                    )
                    clear_indicator = " [+clear_event]" if has_clear else ""
                    print(f"  [OK] {sig['name']}{clear_indicator}")
                else:
                    print(f"  [FAIL] {sig['name']} - {resp.status_code}")
            except Exception as e:
                print(f"  [ERR] {sig['name']} - {e}")
        
        # Update signature IDs in remediation guides
        for guide in REMEDIATION_GUIDES:
            sig_name = [s['name'] for s in FAULT_SIGNATURES if FAULT_SIGNATURES.index(s) + 1 == guide['signature_id']]
            if sig_name and sig_name[0] in sig_ids:
                guide['signature_id'] = sig_ids[sig_name[0]]
        
        # Seed Remediation Guides with sample CLI outputs
        print("\n[2/6] Creating Remediation Guides (with sample CLI outputs)...")
        for guide in REMEDIATION_GUIDES:
            try:
                steps_with_samples = sum(1 for s in guide['steps'] if s.get('sample_cli_output'))
                resp = await client.post(f"{BASE_URL}/remediation/", json=guide)
                if resp.status_code == 201:
                    print(f"  [OK] Guide for sig#{guide['signature_id']} ({steps_with_samples} steps with sample output)")
                else:
                    print(f"  [FAIL] Guide for sig#{guide['signature_id']} - {resp.status_code}")
            except Exception as e:
                print(f"  [ERR] {e}")
        
        # Update signature IDs in workflows
        for wf in REPAIR_WORKFLOWS:
            sig_name = [s['name'] for s in FAULT_SIGNATURES if FAULT_SIGNATURES.index(s) + 1 == wf['signature_id']]
            if sig_name and sig_name[0] in sig_ids:
                wf['signature_id'] = sig_ids[sig_name[0]]
        
        # Seed Repair Workflows
        print("\n[3/6] Creating Repair Workflows...")
        for wf in REPAIR_WORKFLOWS:
            try:
                resp = await client.post(f"{BASE_URL}/workflows/", json=wf)
                if resp.status_code == 201:
                    print(f"  [OK] {wf['metadata']['name']} ({len(wf['steps'])} steps)")
                else:
                    print(f"  [FAIL] {wf['metadata']['name']} - {resp.status_code}")
            except Exception as e:
                print(f"  [ERR] {e}")
        
        # Seed Health Rules
        print("\n[4/6] Creating Health Rules (with telemetry paths)...")
        for rule in HEALTH_RULES:
            try:
                resp = await client.post(f"{BASE_URL}/health-rules/", json=rule)
                if resp.status_code == 201:
                    paths_count = len(rule.get('telemetry_paths', []))
                    print(f"  [OK] {rule['name']} ({paths_count} telemetry paths)")
                else:
                    print(f"  [FAIL] {rule['name']} - {resp.status_code}")
            except Exception as e:
                print(f"  [ERR] {e}")
        
        # Seed CLI Collections with parsers
        print("\n[5/6] Creating CLI Collections (with parsers)...")
        for coll in CLI_COLLECTIONS:
            try:
                resp = await client.post(f"{BASE_URL}/cli-collections/", json=coll)
                if resp.status_code == 201:
                    parser_count = len(coll.get('parsers', []))
                    cmd_count = len(coll.get('commands', []))
                    print(f"  [OK] {coll['name']} ({cmd_count} cmds, {parser_count} parsers)")
                else:
                    print(f"  [FAIL] {coll['name']} - {resp.status_code}")
            except Exception as e:
                print(f"  [ERR] {e}")
        
        # Seed Data Sources
        print("\n[6/6] Creating Data Sources...")
        for src in DATA_SOURCES:
            try:
                resp = await client.post(f"{BASE_URL}/data-sources/", json=src)
                if resp.status_code == 201:
                    print(f"  [OK] {src['name']} ({src['protocol']}://{src['host']})")
                else:
                    print(f"  [FAIL] {src['name']} - {resp.status_code}")
            except Exception as e:
                print(f"  [ERR] {e}")
        
        print("\n" + "=" * 60)
        print("Enhanced demo data seeding complete!")
        print("=" * 60)
        print("\nEnhancements applied:")
        print("  - Fault signatures now include clear_event patterns")
        print("  - Remediation guides include sample_cli_output (healthy/faulty)")
        print("  - CLI collections include parsers with regex field extraction")
        print("  - Health rules have complete telemetry_paths")
        print("=" * 60)


if __name__ == "__main__":
    asyncio.run(seed_data())
