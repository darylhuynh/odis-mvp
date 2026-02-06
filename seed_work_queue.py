#!/usr/bin/env python3
"""Seed script for Work Queue sample data."""
import asyncio
import httpx
from datetime import datetime, timedelta
import random

BASE_URL = "http://localhost:8000/api/v1"

# Sample work queue items representing various scenarios
WORK_QUEUE_ITEMS = [
    # Anomaly Detection - Triggered by Health Intelligence
    {
        "item_id": "WQ-ANM-001",
        "title": "S1 ASIC Memory Leak Detected",
        "description": """Automated health check detected memory leak pattern in S1 ASIC.
        
Memory usage trend shows 2.3% increase over 24 hours.
Current usage: 78.4% (threshold: 85%)
Predicted breach: ~3 days at current rate.

Matched Health Rule: RULE-S1-ASIC-001
Collection: S1_ASIC_HEALTH_COLLECTION""",
        "item_type": "anomaly",
        "priority": "high",
        "status": "new",
        "source_system": "ODIS Health Intelligence",
        "source_id": "HI-2024-001234",
        "customer_id": "CUST-001",
        "customer_name": "Acme Financial Services",
        "device_id": "NCS-5508-01",
        "device_name": "core-router-01.acme.com",
        "context": {
            "metric": "memory_usage_percent",
            "current_value": 78.4,
            "threshold": 85,
            "trend": "increasing",
            "rate_of_change": "2.3% per day",
            "matched_rule": "RULE-S1-ASIC-001"
        },
        "tags": ["asic", "memory", "predictive", "auto-detected"]
    },
    
    # Alert - Threshold Crossed
    {
        "item_id": "WQ-ALT-001",
        "title": "Interface CRC Errors Exceeded Threshold",
        "description": """Interface HundredGigE0/0/0/0 on device core-router-02 has exceeded CRC error threshold.

Current CRC Errors: 1,247 (last 15 min)
Threshold: 1,000
Previous period: 45

This is a 27x increase from the previous measurement period.
Potential physical layer issue or optical degradation.""",
        "item_type": "alert",
        "priority": "critical",
        "status": "new",
        "source_system": "ThousandEyes",
        "source_id": "TE-ALT-789456",
        "source_url": "https://app.thousandeyes.com/alerts/789456",
        "customer_id": "CUST-002",
        "customer_name": "Global Telecom Inc",
        "device_id": "NCS-5501-02",
        "device_name": "core-router-02.globaltelecom.net",
        "context": {
            "interface": "HundredGigE0/0/0/0",
            "error_type": "CRC",
            "current_count": 1247,
            "threshold": 1000,
            "previous_count": 45,
            "time_window": "15 minutes"
        },
        "tags": ["interface", "crc-errors", "optical", "physical-layer"]
    },
    
    # SR Request - Customer Service Request
    {
        "item_id": "WQ-SR-001",
        "title": "SR 695847321 - BGP Session Flapping",
        "description": """Customer reported intermittent BGP session drops with upstream provider.

BGP Neighbor: 192.168.100.1 (AS 65001)
Frequency: 3-4 times per hour
Duration: Sessions down for 30-60 seconds each time
Impact: Brief traffic blackholing during reconvergence

Customer requests root cause analysis and permanent fix.
SLA: 4 hours (Enterprise Premium)""",
        "item_type": "sr_request",
        "priority": "high",
        "status": "assigned",
        "assigned_to": "John Smith",
        "assigned_by": "Auto-Assignment",
        "source_system": "SNTC",
        "source_id": "SR695847321",
        "source_url": "https://mycase.cloudapps.cisco.com/case/695847321",
        "customer_id": "CUST-003",
        "customer_name": "Metro Healthcare Network",
        "device_id": "ASR-9904-01",
        "device_name": "edge-pe-01.metrohealthcare.org",
        "due_date": (datetime.now() + timedelta(hours=4)).isoformat(),
        "sla_target": (datetime.now() + timedelta(hours=4)).isoformat(),
        "context": {
            "sr_number": "695847321",
            "severity": "2",
            "contract_type": "Enterprise Premium",
            "bgp_neighbor": "192.168.100.1",
            "remote_as": 65001,
            "flap_frequency": "3-4 per hour"
        },
        "tags": ["bgp", "flapping", "sla-4hr", "customer-impact"]
    },
    
    # IC Update - New Fault Signature Available
    {
        "item_id": "WQ-ICU-001",
        "title": "New Fault Signature: IOS-XR LPTS Memory Exhaustion",
        "description": """A new fault signature matching your customer profile is available.

Signature: SIG-IOSXR-LPTS-001
Severity: CRITICAL
Affected Products: ASR 9000, NCS 5500, NCS 540

Description: Detects Local Packet Transport Services (LPTS) memory exhaustion 
that can cause control plane instability.

Impact: 3 of your customers run affected platforms.
Recommendation: Review and deploy to proactive monitoring.

Published by: CX Fault Intelligence Team
Version: 1.0.0""",
        "item_type": "ic_update",
        "priority": "medium",
        "status": "new",
        "source_system": "ODIS Global IC Library",
        "source_id": "SIG-IOSXR-LPTS-001",
        "context": {
            "signature_id": "SIG-IOSXR-LPTS-001",
            "signature_version": "1.0.0",
            "affected_products": ["ASR 9000", "NCS 5500", "NCS 540"],
            "severity": "CRITICAL",
            "matching_customers": 3,
            "published_by": "CX Fault Intelligence Team"
        },
        "tags": ["new-signature", "lpts", "ios-xr", "critical"]
    },
    
    # Peer Review - Signature Draft
    {
        "item_id": "WQ-PR-001",
        "title": "Peer Review: SIG-OPTICS-DOM-001 Draft",
        "description": """A new fault signature draft requires your review.

Author: Sarah Chen
Signature: SIG-OPTICS-DOM-001 - Optics DOM Threshold Violation
Target: NCS 5500, NCS 540, 8000 Series

The signature detects optical transceiver DOM (Digital Optical Monitoring) 
values crossing warning or alarm thresholds.

Review Criteria:
- Detection logic accuracy
- Regex pattern correctness
- Remediation steps completeness
- Edge case coverage

Please provide feedback within 2 business days.""",
        "item_type": "peer_review",
        "priority": "medium",
        "status": "pending_review",
        "source_system": "ODIS IC Workbench",
        "source_id": "DRAFT-SIG-OPTICS-DOM-001",
        "context": {
            "draft_type": "fault_signature",
            "author": "Sarah Chen",
            "signature_name": "Optics DOM Threshold Violation",
            "target_platforms": ["NCS 5500", "NCS 540", "8000 Series"],
            "review_deadline": (datetime.now() + timedelta(days=2)).isoformat()
        },
        "tags": ["peer-review", "signature", "optics", "draft"]
    },
    
    # Network Event - Major Outage
    {
        "item_id": "WQ-NE-001",
        "title": "Major Network Event: Multiple Link Failures",
        "description": """Crosswork detected correlated failures across multiple links.

Event Time: 2024-01-28 14:32:00 UTC
Affected Region: US-WEST-2
Affected Links: 4 backbone links

Link Status:
- LA-SEA-01: DOWN (last up 14:31:45)
- LA-SEA-02: DOWN (last up 14:31:47)  
- LA-DEN-01: DEGRADED (50% packet loss)
- SEA-DEN-01: DOWN (last up 14:32:01)

Potential fiber cut or provider issue detected.
Traffic rerouting in progress via backup paths.""",
        "item_type": "network_event",
        "priority": "critical",
        "status": "in_progress",
        "assigned_to": "NOC Team",
        "source_system": "Crosswork Network Controller",
        "source_id": "CNC-EVT-2024012801",
        "source_url": "https://crosswork.cisco.com/events/2024012801",
        "customer_id": "CUST-004",
        "customer_name": "Pacific Data Networks",
        "context": {
            "event_type": "correlated_failures",
            "region": "US-WEST-2",
            "affected_links": ["LA-SEA-01", "LA-SEA-02", "LA-DEN-01", "SEA-DEN-01"],
            "event_time": "2024-01-28T14:32:00Z",
            "probable_cause": "fiber_cut_or_provider_issue"
        },
        "tags": ["outage", "backbone", "fiber", "correlated"]
    },
    
    # Health Check - Failed Proactive Check
    {
        "item_id": "WQ-HC-001",
        "title": "Health Check Failed: Optics Power Degradation",
        "description": """Scheduled health check detected optical power degradation.

Device: ncs5500-pe-03.customer.net
Interface: TenGigE0/0/0/12
Transceiver: QSFP-100G-SR4-S

Rx Power: -8.2 dBm (Warning threshold: -7.0 dBm, Alarm: -10.0 dBm)
Tx Power: -1.8 dBm (Normal range)

Degradation trend: -0.4 dBm over past 7 days
Predicted alarm threshold breach: ~5 days

Recommend proactive transceiver replacement during next maintenance window.""",
        "item_type": "health_check",
        "priority": "medium",
        "status": "new",
        "source_system": "ODIS Health Intelligence",
        "source_id": "HC-2024-005678",
        "customer_id": "CUST-005",
        "customer_name": "Enterprise Solutions Ltd",
        "device_id": "NCS-5500-03",
        "device_name": "ncs5500-pe-03.customer.net",
        "context": {
            "check_type": "optics_dom",
            "interface": "TenGigE0/0/0/12",
            "transceiver": "QSFP-100G-SR4-S",
            "rx_power_dbm": -8.2,
            "rx_warning_threshold": -7.0,
            "rx_alarm_threshold": -10.0,
            "trend": "-0.4 dBm per week",
            "predicted_alarm_days": 5
        },
        "tags": ["optics", "dom", "degradation", "proactive"]
    },
    
    # Case Escalation
    {
        "item_id": "WQ-ESC-001",
        "title": "Escalation: SR 695123456 - Unresolved 48+ Hours",
        "description": """Case has exceeded 48 hours without resolution and requires escalation review.

Original Issue: OSPF adjacency not forming after router replacement
Customer: Tech Corp Industries
Severity: 2 (now recommending Severity 1)
Time Open: 52 hours

Previous Actions:
- Verified configuration (matches working peer)
- Checked cabling (certified by customer)
- MTU settings confirmed
- Debug outputs collected

Customer is experiencing production impact and has requested management escalation.
TAC engineer requests additional resources.""",
        "item_type": "case_escalation",
        "priority": "high",
        "status": "new",
        "source_system": "SNTC",
        "source_id": "SR695123456",
        "source_url": "https://mycase.cloudapps.cisco.com/case/695123456",
        "customer_id": "CUST-006",
        "customer_name": "Tech Corp Industries",
        "context": {
            "sr_number": "695123456",
            "original_severity": 2,
            "recommended_severity": 1,
            "time_open_hours": 52,
            "issue_summary": "OSPF adjacency not forming",
            "escalation_reason": "48hr_no_resolution",
            "customer_impact": "production"
        },
        "tags": ["escalation", "ospf", "severity-upgrade", "48hr"]
    },
    
    # Additional variety items
    {
        "item_id": "WQ-ANM-002",
        "title": "CPU Utilization Spike Pattern Detected",
        "description": "Recurring CPU spikes detected every 4 hours on control plane processor. Pattern suggests scheduled process or potential issue.",
        "item_type": "anomaly",
        "priority": "medium",
        "status": "assigned",
        "assigned_to": "Mike Johnson",
        "source_system": "ODIS Health Intelligence",
        "customer_id": "CUST-001",
        "customer_name": "Acme Financial Services",
        "device_name": "core-router-03.acme.com",
        "context": {"pattern": "4hr_interval", "peak_cpu": 92, "baseline": 35},
        "tags": ["cpu", "pattern", "scheduled"]
    },
    {
        "item_id": "WQ-ALT-002",
        "title": "BGP Prefix Limit Warning",
        "description": "BGP session approaching prefix limit. Current: 850,000 prefixes. Limit: 900,000.",
        "item_type": "alert",
        "priority": "medium",
        "status": "new",
        "source_system": "Crosswork Network Controller",
        "customer_id": "CUST-002",
        "customer_name": "Global Telecom Inc",
        "device_name": "edge-pe-02.globaltelecom.net",
        "context": {"current_prefixes": 850000, "max_prefixes": 900000, "utilization": "94%"},
        "tags": ["bgp", "prefix-limit", "capacity"]
    },
    {
        "item_id": "WQ-SR-002",
        "title": "SR 695999888 - Configuration Assistance",
        "description": "Customer requesting assistance with segment routing configuration for new data center interconnect.",
        "item_type": "sr_request",
        "priority": "low",
        "status": "new",
        "source_system": "SNTC",
        "source_id": "SR695999888",
        "customer_id": "CUST-007",
        "customer_name": "Cloud Services Corp",
        "context": {"request_type": "configuration_assistance", "technology": "segment_routing"},
        "tags": ["sr-mpls", "config", "new-deployment"]
    }
]


async def clear_existing_data():
    """Clear existing work queue items."""
    async with httpx.AsyncClient() as client:
        try:
            # Get all items
            response = await client.get(f"{BASE_URL}/work-queue/?page_size=100")
            if response.status_code == 200:
                data = response.json()
                for item in data.get('items', []):
                    await client.delete(f"{BASE_URL}/work-queue/{item['id']}")
                print(f"Cleared {len(data.get('items', []))} existing work queue items")
        except Exception as e:
            print(f"Warning: Could not clear existing data: {e}")


async def seed_work_queue():
    """Seed work queue with sample items."""
    async with httpx.AsyncClient() as client:
        created = 0
        for item in WORK_QUEUE_ITEMS:
            try:
                response = await client.post(
                    f"{BASE_URL}/work-queue/",
                    json=item
                )
                if response.status_code == 200:
                    created += 1
                    print(f"Created: {item['item_id']} - {item['title'][:50]}...")
                else:
                    print(f"Failed to create {item['item_id']}: {response.status_code}")
            except Exception as e:
                print(f"Error creating {item['item_id']}: {e}")
        
        print(f"\nCreated {created} work queue items")


async def main():
    """Main function."""
    print("="*60)
    print("Work Queue Seeding Script")
    print("="*60)
    
    print("\nClearing existing data...")
    await clear_existing_data()
    
    print("\nSeeding work queue items...")
    await seed_work_queue()
    
    print("\nDone!")


if __name__ == "__main__":
    asyncio.run(main())
