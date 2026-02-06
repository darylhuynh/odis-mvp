# API v1 module
from fastapi import APIRouter
from .signatures import router as signatures_router
from .remediation import router as remediation_router
from .workflows import router as workflows_router
from .tenants import router as tenants_router
from .health_rules import router as health_rules_router
from .cli_collections import router as cli_collections_router
from .data_sources import router as data_sources_router
from .operational_data import router as operational_data_router
from .diagnostic_collections import router as diagnostic_collections_router
from .diagnostic_parsers import router as diagnostic_parsers_router
from .health_check_rules import router as health_check_rules_router
from .health_playbooks import router as health_playbooks_router
from .work_queue import router as work_queue_router
from .ai import router as ai_router
from .chat import router as chat_router

api_router = APIRouter()

# Work Queue (Centralized Task Management)
api_router.include_router(work_queue_router, prefix="/work-queue", tags=["Work Queue"])

# Fault Intelligence
api_router.include_router(signatures_router, prefix="/signatures", tags=["Fault Signatures"])
api_router.include_router(remediation_router, prefix="/remediation", tags=["Remediation Guides"])
api_router.include_router(workflows_router, prefix="/workflows", tags=["Repair Workflows"])

# Health Intelligence (Legacy)
api_router.include_router(health_rules_router, prefix="/health-rules", tags=["Health Rules (Legacy)"])
api_router.include_router(cli_collections_router, prefix="/cli-collections", tags=["CLI Collections (Legacy)"])

# Health Intelligence (New Structure)
api_router.include_router(diagnostic_collections_router, prefix="/diagnostic-collections", tags=["Diagnostic Collection Lists"])
api_router.include_router(diagnostic_parsers_router, prefix="/diagnostic-parsers", tags=["Diagnostic Parsers"])
api_router.include_router(health_check_rules_router, prefix="/health-check-rules", tags=["Health Check Rules"])
api_router.include_router(health_playbooks_router, prefix="/health-playbooks", tags=["Health Playbooks"])

# Operational Data Framework
api_router.include_router(data_sources_router, prefix="/data-sources", tags=["Data Sources"])
api_router.include_router(operational_data_router, prefix="/operational-data", tags=["Operational Data"])

# Settings
api_router.include_router(tenants_router, prefix="/tenants", tags=["Tenants"])

# AI Copilot
api_router.include_router(ai_router, tags=["AI Copilot"])

# Chat / Conversational Interface
api_router.include_router(chat_router, tags=["Chat Interface"])
