# ODIS - Operational Data Intelligence Service

## MVP Overview

The Operational Data Intelligence Service (ODIS) is a Cisco CX service that provides a programmatic, extensible intelligence layer for fault and health intelligence. This MVP implements the IC Workbench - a portal for creating, managing, and delivering fault intelligence.

## Features (MVP)

### Fault Intelligence
- **Fault Signatures**: Create and manage fault detection rules with regex-based pattern matching
- **Remediation Guides**: Step-by-step troubleshooting workflows
- **Repair Workflows**: Machine-readable automation workflows

### Health Intelligence
- **Health Rules**: Define health monitoring rules with thresholds, conditions, and evaluation settings
- **CLI Collections**: Manage CLI command collections for operational data gathering

### Operational Data Framework
- **Data Sources**: Configure and manage operational data sources (devices, APIs, collectors)

### Multi-tenancy
- Support for multiple customers/tenants with isolated data

### API
- REST API for programmatic access to all intelligence types
- Swagger UI documentation at `/docs`
- ReDoc documentation at `/redoc`

## Quick Start

### Prerequisites
- Python 3.10+
- pip

### Installation

1. Create a virtual environment:
```bash
python -m venv venv
venv\Scripts\activate  # Windows
# or
source venv/bin/activate  # Linux/Mac
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Run the application:
```bash
python run.py
```

4. Open your browser to:
- **Web UI**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs

## Project Structure

```
odis-mvp/
├── app/
│   ├── api/
│   │   └── v1/
│   │       ├── signatures.py    # Fault signatures API
│   │       ├── remediation.py   # Remediation guides API
│   │       ├── workflows.py     # Repair workflows API
│   │       └── tenants.py       # Tenants API
│   ├── core/
│   │   └── config.py            # Application settings
│   ├── models/
│   │   ├── fault_signature.py   # Database models
│   │   ├── remediation_guide.py
│   │   ├── repair_workflow.py
│   │   └── tenant.py
│   ├── schemas/
│   │   ├── fault_signature.py   # Pydantic schemas
│   │   ├── remediation_guide.py
│   │   ├── repair_workflow.py
│   │   └── tenant.py
│   ├── templates/               # HTML templates
│   └── main.py                  # FastAPI application
├── data/
│   └── signatures/              # Sample YAML signatures
├── requirements.txt
├── run.py
└── README.md
```

## API Usage Examples

### List Fault Signatures
```bash
curl http://localhost:8000/api/v1/signatures/
```

### Create a Fault Signature
```bash
curl -X POST http://localhost:8000/api/v1/signatures/ \
  -H "Content-Type: application/json" \
  -d '{
    "name": "FAN_TRAY_THERMAL_FAULT",
    "severity": "CRITICAL",
    "description": "Fan tray thermal or voltage fault detected",
    "component": "FAN",
    "product_ids": ["8808-SYS", "8818-SYS"],
    "tags": ["thermal", "voltage", "hardware"],
    "conditions": []
  }'
```

### Get a Specific Signature
```bash
curl http://localhost:8000/api/v1/signatures/1
```

## Schema Specification

The fault signature schema follows the IETF NMOP working group draft for interoperability:

```yaml
name: FAN_TRAY_THERMAL_FAULT
severity: CRITICAL  # CRITICAL, MAJOR, WARNING, MINOR, UNKNOWN
description: "Fault description"
product_ids: ["8808-SYS"]
component: FAN  # FAN, PSU, CHASSIS, LINECARD, etc.
tags: ["thermal", "hardware"]
conditions:
  - event:
      type: syslog
      pattern: "regex pattern"
      match_count: 1
      match_period: 0
```

## Next Steps

- [ ] Add GenAI copilot for signature generation
- [ ] Implement Git repository publishing
- [ ] Implement authentication (OAuth2/SSO)
- [ ] Add CI/CD pipeline validation
- [ ] Add telemetry streaming integration
- [ ] Implement alert correlation engine

## License

Cisco Internal - Confidential
