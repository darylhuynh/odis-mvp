"""Seed demo data for ODIS MVP based on PRD examples."""
import asyncio
import httpx

BASE_URL = "http://localhost:8000/api/v1"

# ============================================================================
# FAULT SIGNATURES - From PRD Examples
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
                    "match_count": 1,
                    "match_period": 0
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
                    "pattern": "PKT_INFRA-FM-2-FAULT_CRITICAL.*PSU.*voltage.*out of range",
                    "match_count": 1,
                    "match_period": 0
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
                    "pattern": "LC/0/(\\d+)/CPU0.*MEMORY.*ECC.*error",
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
                    "pattern": "OPTICS-2-RX_POWER_LOW.*HundredGigE.*Rx power.*below",
                    "match_count": 1,
                    "match_period": 0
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
                    "pattern": "BGP-5-ADJCHANGE.*neighbor (\\d+\\.\\d+\\.\\d+\\.\\d+).*Down",
                    "match_count": 1,
                    "match_period": 0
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
                    "match_count": 5,
                    "match_period": 60
                }
            }
        ]
    }
]

# ============================================================================
# REMEDIATION GUIDES - Linked to Fault Signatures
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
                "escalation_type": None
            },
            {
                "step": 2,
                "name": "Validate Voltage Readings",
                "description": "Check if the Input Voltage is within the expected range.",
                "action": "Verify Input_Vol is between 47000mV and 57500mV. Values of 0 or exceeding 60000mV indicate a fault.",
                "expected_outcome": "Voltage readings validated",
                "cli_commands": ["show environment voltage"],
                "escalation_type": None
            },
            {
                "step": 3,
                "name": "Check Current Readings",
                "description": "Verify the Input Current is non-zero.",
                "action": "Check Input_Cur value. A value of 0 indicates no power draw, confirming hardware failure.",
                "expected_outcome": "Current readings validated",
                "cli_commands": ["show environment current"],
                "escalation_type": None
            },
            {
                "step": 4,
                "name": "Review System Logs",
                "description": "Check for related fault messages in the system logs.",
                "action": "Review recent syslog entries for fan tray related errors.",
                "expected_outcome": "Related log entries identified",
                "cli_commands": ["show logging | include FT", "show logging | include voltage"],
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
                "escalation_type": None
            },
            {
                "step": 2,
                "name": "Verify Input Power",
                "description": "Check if input power to the PSU is within specifications.",
                "action": "Verify AC input voltage is between 200-240V for high-line or 100-127V for low-line.",
                "expected_outcome": "Input power verified",
                "cli_commands": ["show environment power detail"],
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
                "action_select": []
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
                "action_select": []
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
                "action_select": []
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
                "action_select": []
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
                        "pattern": "Rx Power.*(-?\\d+\\.\\d+)\\s*dBm",
                        "outputs": [
                            {"name": "rx_power_dbm", "source": "{{ result.group(1) }}", "type": "float"}
                        ]
                    }
                },
                "action_select": []
            },
            {
                "step_id": "step_2",
                "name": "check_fiber_connectivity",
                "description": "Verify fiber connectivity and cleanliness.",
                "validation": {
                    "eval_cli": {
                        "commands": ["show interfaces {{ interface_name }}"],
                        "pattern": "line protocol is (up|down)",
                        "outputs": [
                            {"name": "line_status", "source": "{{ result.group(1) }}", "type": "string"}
                        ]
                    }
                },
                "action_select": []
            }
        ]
    }
]

# ============================================================================
# HEALTH RULES - Based on PRD Health Intelligence Use Cases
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
        "telemetry_paths": ["Cisco-IOS-XR-wdsysmon-fd-oper:system-monitoring/cpu-utilization"],
        "cli_commands": ["show processes cpu"],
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
        "telemetry_paths": ["Cisco-IOS-XR-nto-misc-oper:memory-summary"],
        "cli_commands": ["show memory summary"],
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
        "telemetry_paths": ["Cisco-IOS-XR-infra-statsd-oper:infra-statistics/interfaces/interface/latest/generic-counters"],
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
        "telemetry_paths": ["Cisco-IOS-XR-controller-optics-oper:optics-oper/optics-ports/optics-port"],
        "cli_commands": ["show controllers optics"],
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
        "oid_paths": ["1.3.6.1.4.1.9.9.91.1.1.1.1.4"],
        "cli_commands": ["show environment temperatures"],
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
        "cli_commands": ["show bgp summary", "show bgp neighbors"],
        "product_ids": ["8808-SYS", "8818-SYS", "ASR-9000"],
        "tags": ["bgp", "routing", "stability"]
    }
]

# ============================================================================
# CLI COLLECTIONS - Diagnostic Data Collection from PRD
# ============================================================================
CLI_COLLECTIONS = [
    {
        "name": "XR_Health_Baseline",
        "description": "Comprehensive health baseline collection for Cisco 8000 Series running IOS-XR. Collects CPU, memory, interface, and environmental data.",
        "category": "health",
        "platform": "IOS-XR",
        "commands": [
            {"command": "show processes cpu", "description": "CPU utilization by process", "timeout": 30, "privileged": False},
            {"command": "show memory summary", "description": "Memory utilization summary", "timeout": 30, "privileged": False},
            {"command": "show platform", "description": "Platform hardware status", "timeout": 30, "privileged": False},
            {"command": "show environment all", "description": "Environmental sensors status", "timeout": 60, "privileged": False},
            {"command": "show interfaces summary", "description": "Interface summary status", "timeout": 30, "privileged": False},
            {"command": "show logging last 100", "description": "Recent system logs", "timeout": 30, "privileged": False}
        ],
        "parsers": [],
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
            {"command": "show controllers optics", "description": "Optics controller details", "timeout": 60, "privileged": False},
            {"command": "show controllers coherentDSP", "description": "Coherent DSP status", "timeout": 60, "privileged": False},
            {"command": "show interfaces HundredGigE brief", "description": "100G interface status", "timeout": 30, "privileged": False},
            {"command": "show inventory", "description": "Hardware inventory", "timeout": 30, "privileged": False}
        ],
        "parsers": [],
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
            {"command": "show bgp summary", "description": "BGP neighbor summary", "timeout": 30, "privileged": False},
            {"command": "show bgp neighbors", "description": "BGP neighbor details", "timeout": 60, "privileged": False},
            {"command": "show ospf neighbor", "description": "OSPF neighbor states", "timeout": 30, "privileged": False},
            {"command": "show isis neighbors", "description": "ISIS neighbor states", "timeout": 30, "privileged": False},
            {"command": "show route summary", "description": "Routing table summary", "timeout": 30, "privileged": False}
        ],
        "parsers": [],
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
            {"command": "s1_sdk_wrapper --counters", "description": "S1 ASIC counters", "timeout": 60, "privileged": True},
            {"command": "s1_sdk_wrapper --serdes", "description": "SerDes status", "timeout": 60, "privileged": True},
            {"command": "s1_sdk_wrapper --memory", "description": "ASIC memory diagnostics", "timeout": 60, "privileged": True},
            {"command": "show platform summary", "description": "SONiC platform status", "timeout": 30, "privileged": False}
        ],
        "parsers": [],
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
            {"command": "show inventory", "description": "Full hardware inventory", "timeout": 60, "privileged": False},
            {"command": "show version", "description": "Software version details", "timeout": 30, "privileged": False},
            {"command": "show license all", "description": "License information", "timeout": 30, "privileged": False},
            {"command": "admin show environment fans", "description": "Fan tray details", "timeout": 30, "privileged": True}
        ],
        "parsers": [],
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


async def seed_data():
    """Seed all demo data via API calls."""
    async with httpx.AsyncClient(timeout=30.0) as client:
        print("=" * 60)
        print("ODIS Demo Data Seeder")
        print("=" * 60)
        
        # Seed Fault Signatures
        print("\n[1/6] Creating Fault Signatures...")
        sig_ids = []
        for sig in FAULT_SIGNATURES:
            try:
                resp = await client.post(f"{BASE_URL}/signatures/", json=sig)
                if resp.status_code == 201:
                    data = resp.json()
                    sig_ids.append(data["id"])
                    print(f"  [OK] Created: {sig['name']}")
                else:
                    print(f"  [FAIL] Failed: {sig['name']} - {resp.text}")
            except Exception as e:
                print(f"  [ERR] Error: {sig['name']} - {e}")
        
        # Seed Remediation Guides
        print("\n[2/6] Creating Remediation Guides...")
        for guide in REMEDIATION_GUIDES:
            try:
                resp = await client.post(f"{BASE_URL}/remediation/", json=guide)
                if resp.status_code == 201:
                    print(f"  [OK] Created guide for signature ID {guide['signature_id']}")
                else:
                    print(f"  [FAIL] Failed guide for signature ID {guide['signature_id']} - {resp.text}")
            except Exception as e:
                print(f"  [FAIL] Error: {e}")
        
        # Seed Repair Workflows
        print("\n[3/6] Creating Repair Workflows...")
        for wf in REPAIR_WORKFLOWS:
            try:
                resp = await client.post(f"{BASE_URL}/workflows/", json=wf)
                if resp.status_code == 201:
                    data = resp.json()
                    print(f"  [OK] Created: {wf['metadata']['name']}")
                else:
                    print(f"  [FAIL] Failed: {wf['metadata']['name']} - {resp.text}")
            except Exception as e:
                print(f"  [FAIL] Error: {e}")
        
        # Seed Health Rules
        print("\n[4/6] Creating Health Rules...")
        for rule in HEALTH_RULES:
            try:
                resp = await client.post(f"{BASE_URL}/health-rules/", json=rule)
                if resp.status_code == 201:
                    print(f"  [OK] Created: {rule['name']}")
                else:
                    print(f"  [FAIL] Failed: {rule['name']} - {resp.text}")
            except Exception as e:
                print(f"  [FAIL] Error: {e}")
        
        # Seed CLI Collections
        print("\n[5/6] Creating CLI Collections...")
        for coll in CLI_COLLECTIONS:
            try:
                resp = await client.post(f"{BASE_URL}/cli-collections/", json=coll)
                if resp.status_code == 201:
                    print(f"  [OK] Created: {coll['name']}")
                else:
                    print(f"  [FAIL] Failed: {coll['name']} - {resp.text}")
            except Exception as e:
                print(f"  [FAIL] Error: {e}")
        
        # Seed Data Sources
        print("\n[6/6] Creating Data Sources...")
        for src in DATA_SOURCES:
            try:
                resp = await client.post(f"{BASE_URL}/data-sources/", json=src)
                if resp.status_code == 201:
                    print(f"  [OK] Created: {src['name']}")
                else:
                    print(f"  [FAIL] Failed: {src['name']} - {resp.text}")
            except Exception as e:
                print(f"  [FAIL] Error: {e}")
        
        print("\n" + "=" * 60)
        print("Demo data seeding complete!")
        print("=" * 60)


if __name__ == "__main__":
    asyncio.run(seed_data())
