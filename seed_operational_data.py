#!/usr/bin/env python3
"""Seed script for operational data from CSOne and Mimir sources."""
import asyncio
import httpx
from datetime import datetime, timedelta
import random

BASE_URL = "http://localhost:8000/api/v1"

# Sample Support Cases from CSOne
SUPPORT_CASES = [
    {
        "data_source_id": 5,  # csone-api
        "data_source_name": "csone-api",
        "data_type": "support_case",
        "record_id": "SR-694521847",
        "title": "Fan Tray FT1 reporting voltage sensor failure on 8808 spine router",
        "summary": "Customer reports PKT_INFRA-FM-2-FAULT_CRITICAL alarm on spine router core-rtr-01. Fan tray FT1 showing Input_Vol sensor read failure. Router is in production DC-West fabric handling critical AI workloads.",
        "severity": "critical",
        "status": "in_progress",
        "category": "Hardware - Environmental",
        "device_id": "FOC2451X1AB",
        "product_id": "8808-SYS",
        "external_created_at": (datetime.now() - timedelta(days=2)).isoformat(),
        "external_updated_at": (datetime.now() - timedelta(hours=4)).isoformat(),
        "data": {
            "contract_id": "CTR-9876543",
            "customer_name": "Acme Corp",
            "engineer": "TAC-JSmith",
            "priority": "P1",
            "problem_description": "Fan tray voltage sensor failure causing environmental alarms",
            "troubleshooting_notes": [
                "Verified show environment all output - Input_Vol showing '-'",
                "Reviewed syslog - PKT_INFRA-FM-2-FAULT_CRITICAL confirmed",
                "Recommended fan tray reseat - issue persists",
                "RMA approved - awaiting shipment"
            ],
            "attachments": ["show_tech_20260126.txt", "syslog_export.log"]
        }
    },
    {
        "data_source_id": 5,
        "data_source_name": "csone-api",
        "data_type": "support_case",
        "record_id": "SR-694518923",
        "title": "High CPU utilization on Nexus 9336C-FX2 during EVPN route convergence",
        "summary": "Customer experiencing 85%+ CPU during route convergence events in their VXLAN EVPN fabric. Impact on control plane stability during maintenance windows.",
        "severity": "high",
        "status": "in_progress",
        "category": "Software - Control Plane",
        "device_id": "SAL2133ABCD",
        "product_id": "N9K-C9336C-FX2",
        "external_created_at": (datetime.now() - timedelta(days=5)).isoformat(),
        "external_updated_at": (datetime.now() - timedelta(days=1)).isoformat(),
        "data": {
            "contract_id": "CTR-8765432",
            "customer_name": "TechCorp Industries",
            "engineer": "TAC-MJones",
            "priority": "P2",
            "software_version": "10.3(2)",
            "problem_description": "Control plane instability during EVPN convergence",
            "root_cause": "Known issue CSCwx12345 - EVPN route processing optimization",
            "resolution": "Upgrade to 10.3(3) recommended - fix included"
        }
    },
    {
        "data_source_id": 5,
        "data_source_name": "csone-api",
        "data_type": "support_case",
        "record_id": "SR-694512456",
        "title": "Optics DOM readings showing degraded Rx power on 400G-ZR module",
        "summary": "400GBASE-ZR optics showing -18.5 dBm Rx power (threshold -14 dBm). Link still operational but approaching failure threshold. DWDM coherent link over 120km span.",
        "severity": "medium",
        "status": "open",
        "category": "Hardware - Optics",
        "device_id": "FOC2389Y2CD",
        "product_id": "QDD-400G-ZR-S",
        "external_created_at": (datetime.now() - timedelta(days=1)).isoformat(),
        "external_updated_at": (datetime.now() - timedelta(hours=2)).isoformat(),
        "data": {
            "contract_id": "CTR-7654321",
            "customer_name": "GlobalNet Telecom",
            "engineer": "TAC-AKumar",
            "priority": "P3",
            "optical_readings": {
                "tx_power": "-1.2 dBm",
                "rx_power": "-18.5 dBm",
                "laser_temp": "42.3C",
                "osnr": "28.5 dB"
            },
            "troubleshooting_notes": [
                "Fiber cleaning completed - no improvement",
                "OTDR test scheduled to verify fiber integrity",
                "Possible amplifier degradation in DWDM system"
            ]
        }
    },
    {
        "data_source_id": 5,
        "data_source_name": "csone-api",
        "data_type": "support_case",
        "record_id": "SR-694508789",
        "title": "Memory leak in BGP process after route policy change",
        "summary": "BGP process memory utilization growing 2% daily after implementing new route-map. Currently at 78% memory utilization.",
        "severity": "high",
        "status": "resolved",
        "category": "Software - Memory",
        "device_id": "FOC2456X3EF",
        "product_id": "8201-SYS",
        "external_created_at": (datetime.now() - timedelta(days=10)).isoformat(),
        "external_updated_at": (datetime.now() - timedelta(days=3)).isoformat(),
        "data": {
            "contract_id": "CTR-6543210",
            "customer_name": "CloudScale Inc",
            "engineer": "TAC-LChen",
            "priority": "P2",
            "software_version": "IOS XR 7.9.2",
            "root_cause": "CSCwy67890 - Memory leak in RPL evaluation with large community lists",
            "resolution": "Applied SMU ios-xr-7.9.2.CSCwy67890.tar - memory stable post-fix"
        }
    },
    {
        "data_source_id": 5,
        "data_source_name": "csone-api",
        "data_type": "support_case",
        "record_id": "SR-694505123",
        "title": "PSU redundancy lost after firmware upgrade",
        "summary": "After IOS XR 7.10.1 upgrade, PSU redundancy showing as degraded. Both PSUs individually healthy but system reports single PSU mode.",
        "severity": "medium",
        "status": "closed",
        "category": "Software - Platform",
        "device_id": "FOC2467Y4GH",
        "product_id": "8818-SYS",
        "external_created_at": (datetime.now() - timedelta(days=15)).isoformat(),
        "external_updated_at": (datetime.now() - timedelta(days=7)).isoformat(),
        "data": {
            "contract_id": "CTR-5432109",
            "customer_name": "DataCenter One",
            "engineer": "TAC-RWilson",
            "priority": "P3",
            "resolution": "PSU firmware update to v2.3.1 resolved the issue"
        }
    }
]

# Sample RMA records from CSOne
RMA_RECORDS = [
    {
        "data_source_id": 5,
        "data_source_name": "csone-api",
        "data_type": "rma",
        "record_id": "RMA-800123456",
        "title": "RMA for Fan Tray 8808-FAN - Voltage Sensor Failure",
        "summary": "Replacement fan tray for FOC2451X1AB. Original unit failed with PKT_INFRA-FM-2-FAULT_CRITICAL alarm. Advance replacement shipped.",
        "severity": "high",
        "status": "in_progress",
        "category": "Hardware Replacement",
        "device_id": "FOC2451X1AB",
        "product_id": "8808-FAN",
        "external_created_at": (datetime.now() - timedelta(days=1)).isoformat(),
        "external_updated_at": (datetime.now() - timedelta(hours=6)).isoformat(),
        "data": {
            "sr_reference": "SR-694521847",
            "shipping_tracking": "1Z999AA10123456784",
            "replacement_pid": "8808-FAN=",
            "eta": (datetime.now() + timedelta(days=1)).strftime("%Y-%m-%d"),
            "rma_type": "Advance Replacement",
            "failure_mode": "Voltage sensor read failure"
        }
    },
    {
        "data_source_id": 5,
        "data_source_name": "csone-api",
        "data_type": "rma",
        "record_id": "RMA-800119876",
        "title": "RMA for 400G-ZR Optics - Pre-emptive Replacement",
        "summary": "Pre-emptive replacement for degraded 400G-ZR optics before complete failure. Customer approved proactive RMA.",
        "severity": "medium",
        "status": "open",
        "category": "Hardware Replacement",
        "device_id": "FOC2389Y2CD",
        "product_id": "QDD-400G-ZR-S",
        "external_created_at": (datetime.now() - timedelta(hours=12)).isoformat(),
        "external_updated_at": (datetime.now() - timedelta(hours=1)).isoformat(),
        "data": {
            "sr_reference": "SR-694512456",
            "rma_type": "Proactive Replacement",
            "failure_mode": "Rx power degradation approaching threshold",
            "approval_status": "Pending shipment"
        }
    }
]

# Sample Lifecycle/EoX data from Mimir
LIFECYCLE_RECORDS = [
    {
        "data_source_id": 6,  # mimir-lifecycle-api
        "data_source_name": "mimir-lifecycle-api",
        "data_type": "lifecycle",
        "record_id": "EOX-8808-SYS",
        "title": "Cisco 8808 Router Lifecycle Status",
        "summary": "Product lifecycle milestones for Cisco 8808 modular router platform. Currently in active sales with no announced end-of-life.",
        "severity": "low",
        "status": "active",
        "category": "Product Lifecycle",
        "product_id": "8808-SYS",
        "external_created_at": (datetime.now() - timedelta(days=365)).isoformat(),
        "external_updated_at": (datetime.now() - timedelta(days=30)).isoformat(),
        "data": {
            "product_family": "Cisco 8000 Series",
            "lifecycle_status": "Active",
            "first_ship_date": "2021-03-15",
            "end_of_sale": None,
            "end_of_sw_maintenance": None,
            "end_of_security_vuln_support": None,
            "end_of_support": None,
            "recommended_replacement": None,
            "current_software": "IOS XR 7.11.1",
            "recommended_software": "IOS XR 24.1.1"
        }
    },
    {
        "data_source_id": 6,
        "data_source_name": "mimir-lifecycle-api",
        "data_type": "lifecycle",
        "record_id": "EOX-N9K-C9336C-FX2",
        "title": "Nexus 9336C-FX2 Lifecycle Status",
        "summary": "Product lifecycle milestones for Nexus 9336C-FX2 switch. Active product with no announced EoX dates.",
        "severity": "low",
        "status": "active",
        "category": "Product Lifecycle",
        "product_id": "N9K-C9336C-FX2",
        "external_created_at": (datetime.now() - timedelta(days=300)).isoformat(),
        "external_updated_at": (datetime.now() - timedelta(days=14)).isoformat(),
        "data": {
            "product_family": "Nexus 9000 Series",
            "lifecycle_status": "Active",
            "first_ship_date": "2019-06-01",
            "end_of_sale": None,
            "current_software": "NX-OS 10.3(3)",
            "recommended_software": "NX-OS 10.4(1)"
        }
    },
    {
        "data_source_id": 6,
        "data_source_name": "mimir-lifecycle-api",
        "data_type": "lifecycle",
        "record_id": "EOX-N9K-C9372PX",
        "title": "Nexus 9372PX End-of-Life Announcement",
        "summary": "Product has reached End-of-Sale. End-of-Support date announced. Migration to N9K-C9372PX-E recommended.",
        "severity": "high",
        "status": "end_of_sale",
        "category": "Product Lifecycle",
        "product_id": "N9K-C9372PX",
        "external_created_at": (datetime.now() - timedelta(days=730)).isoformat(),
        "external_updated_at": (datetime.now() - timedelta(days=60)).isoformat(),
        "data": {
            "product_family": "Nexus 9000 Series",
            "lifecycle_status": "End of Sale",
            "first_ship_date": "2014-11-01",
            "end_of_sale": "2023-07-31",
            "end_of_sw_maintenance": "2024-07-31",
            "end_of_security_vuln_support": "2025-07-31",
            "end_of_support": "2028-07-31",
            "recommended_replacement": "N9K-C9372PX-E",
            "migration_guide": "https://www.cisco.com/c/en/us/products/collateral/switches/nexus-9000-series-switches/eos-eol-notice-c51-744890.html"
        }
    },
    {
        "data_source_id": 6,
        "data_source_name": "mimir-lifecycle-api",
        "data_type": "lifecycle",
        "record_id": "EOX-WS-C3850-24T",
        "title": "Catalyst 3850 End-of-Life - Critical Migration Required",
        "summary": "Product past End-of-SW-Maintenance. Security vulnerability support ending soon. Immediate migration to Catalyst 9300 recommended.",
        "severity": "critical",
        "status": "end_of_life",
        "category": "Product Lifecycle",
        "product_id": "WS-C3850-24T-S",
        "external_created_at": (datetime.now() - timedelta(days=1825)).isoformat(),
        "external_updated_at": (datetime.now() - timedelta(days=7)).isoformat(),
        "data": {
            "product_family": "Catalyst 3850 Series",
            "lifecycle_status": "End of Life",
            "first_ship_date": "2013-07-01",
            "end_of_sale": "2020-10-31",
            "end_of_sw_maintenance": "2022-10-31",
            "end_of_security_vuln_support": "2026-04-30",
            "end_of_support": "2025-10-31",
            "recommended_replacement": "C9300-24T-A",
            "migration_urgency": "High - Security support ending soon"
        }
    },
    {
        "data_source_id": 6,
        "data_source_name": "mimir-lifecycle-api",
        "data_type": "lifecycle",
        "record_id": "EOX-QDD-400G-ZR-S",
        "title": "400G ZR Optics Lifecycle Status",
        "summary": "400GBASE-ZR coherent optics lifecycle status. Active product with full support.",
        "severity": "low",
        "status": "active",
        "category": "Product Lifecycle",
        "product_id": "QDD-400G-ZR-S",
        "external_created_at": (datetime.now() - timedelta(days=200)).isoformat(),
        "external_updated_at": (datetime.now() - timedelta(days=45)).isoformat(),
        "data": {
            "product_family": "Cisco Optics",
            "lifecycle_status": "Active",
            "first_ship_date": "2022-01-15",
            "form_factor": "QSFP-DD",
            "max_reach": "120km",
            "wavelength": "C-Band DWDM"
        }
    }
]

# Sample Field Notices
FIELD_NOTICES = [
    {
        "data_source_id": 5,
        "data_source_name": "csone-api",
        "data_type": "field_notice",
        "record_id": "FN-74521",
        "title": "Field Notice: 8800 Fan Tray Voltage Sensor False Alarms",
        "summary": "Some 8808-FAN modules manufactured in Q1 2025 may report false voltage sensor alarms. Firmware update available to resolve.",
        "severity": "medium",
        "status": "active",
        "category": "Hardware Advisory",
        "product_id": "8808-FAN",
        "external_created_at": (datetime.now() - timedelta(days=45)).isoformat(),
        "external_updated_at": (datetime.now() - timedelta(days=10)).isoformat(),
        "data": {
            "affected_serials": "FOC244* to FOC246*",
            "affected_firmware": "v2.0.x to v2.2.x",
            "resolution": "Upgrade fan tray firmware to v2.3.1 or later",
            "workaround": "Monitor actual fan RPM to differentiate false alarms",
            "bulletin_url": "https://www.cisco.com/c/en/us/support/docs/field-notices/745/fn74521.html"
        }
    }
]


async def seed_data():
    """Seed operational data records."""
    async with httpx.AsyncClient(timeout=30.0) as client:
        all_records = SUPPORT_CASES + RMA_RECORDS + LIFECYCLE_RECORDS + FIELD_NOTICES
        
        print(f"\n{'='*60}")
        print("Seeding Operational Data")
        print(f"{'='*60}\n")
        
        success_count = 0
        error_count = 0
        
        for record in all_records:
            try:
                response = await client.post(
                    f"{BASE_URL}/operational-data/",
                    json=record
                )
                if response.status_code == 201:
                    print(f"  [OK] {record['data_type']}: {record['record_id']}")
                    success_count += 1
                else:
                    print(f"  [FAIL] {record['record_id']}: {response.status_code} - {response.text[:100]}")
                    error_count += 1
            except Exception as e:
                print(f"  [ERROR] {record['record_id']}: {e}")
                error_count += 1
        
        print(f"\n{'='*60}")
        print(f"Results: {success_count} created, {error_count} errors")
        print(f"{'='*60}\n")


if __name__ == "__main__":
    asyncio.run(seed_data())
