"""ODIS - Operational Data Intelligence Service - Main Application."""
from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse
from contextlib import asynccontextmanager
import os

from app.core.config import settings
from app.api.v1 import api_router
from app.models.base import init_db, async_session
from app.models.tenant import TenantModel
from sqlalchemy import select


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager."""
    # Startup
    await init_db()
    
    # Create default tenant if not exists
    async with async_session() as session:
        query = select(TenantModel).where(TenantModel.id == settings.DEFAULT_TENANT)
        result = await session.execute(query)
        if not result.scalar_one_or_none():
            default_tenant = TenantModel(
                id=settings.DEFAULT_TENANT,
                name="Default Tenant",
                description="Default tenant for development"
            )
            session.add(default_tenant)
            await session.commit()
    
    yield
    # Shutdown


app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="Operational Data Intelligence Service for fault and health intelligence",
    lifespan=lifespan,
    redoc_url=None  # Disabled - CDN blocked on corporate networks
)

# Mount static files
static_path = os.path.join(os.path.dirname(__file__), "static")
if os.path.exists(static_path):
    app.mount("/static", StaticFiles(directory=static_path), name="static")

# Templates
templates_path = os.path.join(os.path.dirname(__file__), "templates")
templates = Jinja2Templates(directory=templates_path)

# Include API routes
app.include_router(api_router, prefix="/api/v1")


@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    """Render the home page / IC Workbench."""
    return templates.TemplateResponse("index.html", {
        "request": request,
        "app_name": settings.APP_NAME,
        "version": settings.APP_VERSION
    })


# Work Queue Routes
@app.get("/work-queue", response_class=HTMLResponse)
async def work_queue_page(request: Request):
    """Render the work queue page."""
    return templates.TemplateResponse("work_queue.html", {
        "request": request,
        "app_name": settings.APP_NAME
    })


@app.get("/signatures", response_class=HTMLResponse)
async def signatures_page(request: Request):
    """Render the fault signatures management page."""
    return templates.TemplateResponse("signatures.html", {
        "request": request,
        "app_name": settings.APP_NAME
    })


@app.get("/signatures/new", response_class=HTMLResponse)
async def new_signature_page(request: Request):
    """Render the new signature creation page."""
    return templates.TemplateResponse("signature_form.html", {
        "request": request,
        "app_name": settings.APP_NAME,
        "mode": "create"
    })


@app.get("/signatures/{signature_id}", response_class=HTMLResponse)
async def signature_detail_page(request: Request, signature_id: int):
    """Render the signature detail page."""
    return templates.TemplateResponse("signature_detail.html", {
        "request": request,
        "app_name": settings.APP_NAME,
        "signature_id": signature_id
    })


@app.get("/signatures/{signature_id}/edit", response_class=HTMLResponse)
async def edit_signature_page(request: Request, signature_id: int):
    """Render the signature edit page."""
    return templates.TemplateResponse("signature_form.html", {
        "request": request,
        "app_name": settings.APP_NAME,
        "mode": "edit",
        "signature_id": signature_id
    })


# Remediation Guides Routes
@app.get("/remediation", response_class=HTMLResponse)
async def remediation_page(request: Request):
    """Render the remediation guides management page."""
    return templates.TemplateResponse("remediation.html", {
        "request": request,
        "app_name": settings.APP_NAME
    })


@app.get("/remediation/new", response_class=HTMLResponse)
async def new_remediation_page(request: Request):
    """Render the new remediation guide creation page."""
    return templates.TemplateResponse("remediation_form.html", {
        "request": request,
        "app_name": settings.APP_NAME,
        "mode": "create"
    })


@app.get("/remediation/{guide_id}", response_class=HTMLResponse)
async def remediation_detail_page(request: Request, guide_id: int):
    """Render the remediation guide detail page."""
    return templates.TemplateResponse("remediation_detail.html", {
        "request": request,
        "app_name": settings.APP_NAME,
        "guide_id": guide_id
    })


@app.get("/remediation/{guide_id}/edit", response_class=HTMLResponse)
async def edit_remediation_page(request: Request, guide_id: int):
    """Render the remediation guide edit page."""
    return templates.TemplateResponse("remediation_form.html", {
        "request": request,
        "app_name": settings.APP_NAME,
        "mode": "edit",
        "guide_id": guide_id
    })


# Repair Workflows Routes
@app.get("/workflows", response_class=HTMLResponse)
async def workflows_page(request: Request):
    """Render the repair workflows management page."""
    return templates.TemplateResponse("workflows.html", {
        "request": request,
        "app_name": settings.APP_NAME
    })


@app.get("/workflows/new", response_class=HTMLResponse)
async def new_workflow_page(request: Request):
    """Render the new workflow creation page."""
    return templates.TemplateResponse("workflow_form.html", {
        "request": request,
        "app_name": settings.APP_NAME,
        "mode": "create"
    })


@app.get("/workflows/{workflow_id}/edit", response_class=HTMLResponse)
async def edit_workflow_page(request: Request, workflow_id: int):
    """Render the workflow edit page."""
    return templates.TemplateResponse("workflow_form.html", {
        "request": request,
        "app_name": settings.APP_NAME,
        "mode": "edit",
        "workflow_id": workflow_id
    })


# Health Rules Routes
@app.get("/health-rules", response_class=HTMLResponse)
async def health_rules_page(request: Request):
    """Render the health rules management page."""
    return templates.TemplateResponse("health_rules.html", {
        "request": request,
        "app_name": settings.APP_NAME
    })


@app.get("/health-rules/new", response_class=HTMLResponse)
async def new_health_rule_page(request: Request):
    """Render the new health rule creation page."""
    return templates.TemplateResponse("health_rule_form.html", {
        "request": request,
        "app_name": settings.APP_NAME,
        "mode": "create"
    })


@app.get("/health-rules/{rule_id}", response_class=HTMLResponse)
async def health_rule_detail_page(request: Request, rule_id: int):
    """Render the health rule detail page."""
    return templates.TemplateResponse("health_rule_detail.html", {
        "request": request,
        "app_name": settings.APP_NAME,
        "rule_id": rule_id
    })


@app.get("/health-rules/{rule_id}/edit", response_class=HTMLResponse)
async def edit_health_rule_page(request: Request, rule_id: int):
    """Render the health rule edit page."""
    return templates.TemplateResponse("health_rule_form.html", {
        "request": request,
        "app_name": settings.APP_NAME,
        "mode": "edit",
        "rule_id": rule_id
    })


# CLI Collections Routes
@app.get("/cli-collections", response_class=HTMLResponse)
async def cli_collections_page(request: Request):
    """Render the CLI collections management page."""
    return templates.TemplateResponse("cli_collections.html", {
        "request": request,
        "app_name": settings.APP_NAME
    })


@app.get("/cli-collections/new", response_class=HTMLResponse)
async def new_cli_collection_page(request: Request):
    """Render the new CLI collection creation page."""
    return templates.TemplateResponse("cli_collection_form.html", {
        "request": request,
        "app_name": settings.APP_NAME,
        "mode": "create"
    })


@app.get("/cli-collections/{collection_id}/edit", response_class=HTMLResponse)
async def edit_cli_collection_page(request: Request, collection_id: int):
    """Render the CLI collection edit page."""
    return templates.TemplateResponse("cli_collection_form.html", {
        "request": request,
        "app_name": settings.APP_NAME,
        "mode": "edit",
        "collection_id": collection_id
    })


# New Health Intelligence Routes
@app.get("/diagnostic-collections", response_class=HTMLResponse)
async def diagnostic_collections_page(request: Request):
    """Render the diagnostic collection lists page."""
    return templates.TemplateResponse("diagnostic_collections.html", {
        "request": request,
        "app_name": settings.APP_NAME
    })


@app.get("/diagnostic-parsers", response_class=HTMLResponse)
async def diagnostic_parsers_page(request: Request):
    """Render the diagnostic data parsers page."""
    return templates.TemplateResponse("diagnostic_parsers.html", {
        "request": request,
        "app_name": settings.APP_NAME
    })


@app.get("/health-check-rules", response_class=HTMLResponse)
async def health_check_rules_page(request: Request):
    """Render the health check rules page."""
    return templates.TemplateResponse("health_check_rules.html", {
        "request": request,
        "app_name": settings.APP_NAME
    })


@app.get("/diagnostic-collections/new", response_class=HTMLResponse)
async def new_diagnostic_collection_page(request: Request):
    """Render the new diagnostic collection form."""
    return templates.TemplateResponse("diagnostic_collection_form.html", {
        "request": request,
        "app_name": settings.APP_NAME,
        "mode": "create"
    })


@app.get("/diagnostic-collections/{collection_id}/edit", response_class=HTMLResponse)
async def edit_diagnostic_collection_page(request: Request, collection_id: int):
    """Render the diagnostic collection edit form."""
    return templates.TemplateResponse("diagnostic_collection_form.html", {
        "request": request,
        "app_name": settings.APP_NAME,
        "mode": "edit",
        "collection_id": collection_id
    })


@app.get("/diagnostic-parsers/new", response_class=HTMLResponse)
async def new_diagnostic_parser_page(request: Request):
    """Render the new diagnostic parser form."""
    return templates.TemplateResponse("diagnostic_parser_form.html", {
        "request": request,
        "app_name": settings.APP_NAME,
        "mode": "create"
    })


@app.get("/diagnostic-parsers/{parser_id}/edit", response_class=HTMLResponse)
async def edit_diagnostic_parser_page(request: Request, parser_id: int):
    """Render the diagnostic parser edit form."""
    return templates.TemplateResponse("diagnostic_parser_form.html", {
        "request": request,
        "app_name": settings.APP_NAME,
        "mode": "edit",
        "parser_id": parser_id
    })


@app.get("/health-check-rules/new", response_class=HTMLResponse)
async def new_health_check_rule_page(request: Request):
    """Render the new health check rule form."""
    return templates.TemplateResponse("health_check_rule_form.html", {
        "request": request,
        "app_name": settings.APP_NAME,
        "mode": "create"
    })


@app.get("/health-check-rules/{rule_id}/edit", response_class=HTMLResponse)
async def edit_health_check_rule_page(request: Request, rule_id: int):
    """Render the health check rule edit form."""
    return templates.TemplateResponse("health_check_rule_form.html", {
        "request": request,
        "app_name": settings.APP_NAME,
        "mode": "edit",
        "rule_id": rule_id
    })


# Health Playbooks Routes
@app.get("/health-playbooks", response_class=HTMLResponse)
async def health_playbooks_page(request: Request):
    """Render the health playbooks page."""
    return templates.TemplateResponse("health_playbooks.html", {
        "request": request,
        "app_name": settings.APP_NAME
    })


@app.get("/health-playbooks/new", response_class=HTMLResponse)
async def new_health_playbook_page(request: Request):
    """Render the new health playbook form."""
    return templates.TemplateResponse("health_playbook_form.html", {
        "request": request,
        "app_name": settings.APP_NAME,
        "mode": "create"
    })


@app.get("/health-playbooks/{playbook_id}", response_class=HTMLResponse)
async def health_playbook_detail_page(request: Request, playbook_id: int):
    """Render the health playbook detail page."""
    return templates.TemplateResponse("health_playbook_detail.html", {
        "request": request,
        "app_name": settings.APP_NAME,
        "playbook_id": playbook_id
    })


@app.get("/health-playbooks/{playbook_id}/edit", response_class=HTMLResponse)
async def edit_health_playbook_page(request: Request, playbook_id: int):
    """Render the health playbook edit form."""
    return templates.TemplateResponse("health_playbook_form.html", {
        "request": request,
        "app_name": settings.APP_NAME,
        "mode": "edit",
        "playbook_id": playbook_id
    })


# Health Analysis Route
@app.get("/health-analysis", response_class=HTMLResponse)
async def health_analysis_page(request: Request):
    """Render the health analysis workbench page."""
    return templates.TemplateResponse("health_analysis.html", {
        "request": request,
        "app_name": settings.APP_NAME
    })


# Support Case Analysis Routes
@app.get("/support-case-analysis", response_class=HTMLResponse)
async def support_case_analysis_page(request: Request):
    """Render the support case health assessment page."""
    return templates.TemplateResponse("support_case_analysis.html", {
        "request": request,
        "app_name": settings.APP_NAME
    })


# Health Analytics Platform Routes
@app.get("/health-analytics", response_class=HTMLResponse)
async def health_analytics_page(request: Request):
    """Render the health analytics dashboard page."""
    return templates.TemplateResponse("health_analytics.html", {
        "request": request,
        "app_name": settings.APP_NAME
    })


# Data Sources Routes
@app.get("/data-sources", response_class=HTMLResponse)
async def data_sources_page(request: Request):
    """Render the data sources management page."""
    return templates.TemplateResponse("data_sources.html", {
        "request": request,
        "app_name": settings.APP_NAME
    })


@app.get("/data-sources/new", response_class=HTMLResponse)
async def new_data_source_page(request: Request):
    """Render the new data source creation page."""
    return templates.TemplateResponse("data_source_form.html", {
        "request": request,
        "app_name": settings.APP_NAME,
        "mode": "create"
    })


@app.get("/data-sources/{source_id}/edit", response_class=HTMLResponse)
async def edit_data_source_page(request: Request, source_id: int):
    """Render the data source edit page."""
    return templates.TemplateResponse("data_source_form.html", {
        "request": request,
        "app_name": settings.APP_NAME,
        "mode": "edit",
        "source_id": source_id
    })


# Data Browser Route
@app.get("/data-browser", response_class=HTMLResponse)
async def data_browser_page(request: Request):
    """Render the operational data browser page."""
    return templates.TemplateResponse("data_browser.html", {
        "request": request,
        "app_name": settings.APP_NAME
    })


# Tenants Route
@app.get("/tenants", response_class=HTMLResponse)
async def tenants_page(request: Request):
    """Render the tenants management page."""
    return templates.TemplateResponse("tenants.html", {
        "request": request,
        "app_name": settings.APP_NAME
    })


# Global IC Library Route
@app.get("/global-library", response_class=HTMLResponse)
async def global_library_page(request: Request):
    """Render the global IC library page for cross-tenant learning."""
    return templates.TemplateResponse("global_library.html", {
        "request": request,
        "app_name": settings.APP_NAME
    })


# MCP Services Route
@app.get("/mcp-services", response_class=HTMLResponse)
async def mcp_services_page(request: Request):
    """Render the MCP services configuration page."""
    return templates.TemplateResponse("mcp_services.html", {
        "request": request,
        "app_name": settings.APP_NAME
    })


# API Server Route
@app.get("/api-server", response_class=HTMLResponse)
async def api_server_page(request: Request):
    """Render the API server configuration page."""
    return templates.TemplateResponse("api_server.html", {
        "request": request,
        "app_name": settings.APP_NAME,
        "version": settings.APP_VERSION
    })


# Intelligence-as-Code Route (Git + CI/CD combined)
@app.get("/intelligence-as-code", response_class=HTMLResponse)
async def intelligence_as_code_page(request: Request):
    """Render the Intelligence-as-Code page with Git and CI/CD tabs."""
    return templates.TemplateResponse("intelligence_as_code.html", {
        "request": request,
        "app_name": settings.APP_NAME
    })


# Vendor Support Route (Settings section)
@app.get("/vendor-support", response_class=HTMLResponse)
async def vendor_support_page(request: Request):
    """Render the vendor and NOS support page."""
    return templates.TemplateResponse("vendor_support.html", {
        "request": request,
        "app_name": settings.APP_NAME
    })


# Intelligence Chat Route
@app.get("/intelligence-chat", response_class=HTMLResponse)
async def intelligence_chat_page(request: Request):
    """Render the conversational intelligence assistant page."""
    return templates.TemplateResponse("intelligence_chat.html", {
        "request": request,
        "app_name": settings.APP_NAME
    })


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy", "version": settings.APP_VERSION}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.DEBUG
    )
