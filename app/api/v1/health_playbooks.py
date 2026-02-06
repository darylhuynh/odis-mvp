"""Health Playbook API endpoints."""
from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import PlainTextResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, or_
from typing import Optional
from datetime import datetime

from app.models.base import get_db
from app.models.health_playbook import HealthPlaybookModel
from app.models.diagnostic_collection import DiagnosticCollectionModel
from app.models.diagnostic_parser import DiagnosticParserModel
from app.models.health_check_rule import HealthCheckRuleModel
from app.schemas.health_playbook import (
    HealthPlaybook,
    HealthPlaybookCreate,
    HealthPlaybookUpdate,
    HealthPlaybookList
)

router = APIRouter(tags=["Health Playbooks"])


@router.get("/", response_model=HealthPlaybookList)
async def list_health_playbooks(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=1000),
    search: Optional[str] = None,
    category: Optional[str] = None,
    component: Optional[str] = None,
    is_enabled: Optional[bool] = None,
    tenant_id: str = "default",
    db: AsyncSession = Depends(get_db)
):
    """List all health playbooks with filtering and pagination."""
    query = select(HealthPlaybookModel).where(HealthPlaybookModel.tenant_id == tenant_id)
    count_query = select(func.count(HealthPlaybookModel.id)).where(HealthPlaybookModel.tenant_id == tenant_id)
    
    if search:
        search_filter = or_(
            HealthPlaybookModel.name.ilike(f"%{search}%"),
            HealthPlaybookModel.description.ilike(f"%{search}%"),
            HealthPlaybookModel.playbook_id.ilike(f"%{search}%")
        )
        query = query.where(search_filter)
        count_query = count_query.where(search_filter)
    
    if category:
        query = query.where(HealthPlaybookModel.category == category)
        count_query = count_query.where(HealthPlaybookModel.category == category)
    
    if component:
        query = query.where(HealthPlaybookModel.component == component)
        count_query = count_query.where(HealthPlaybookModel.component == component)
    
    if is_enabled is not None:
        query = query.where(HealthPlaybookModel.is_enabled == is_enabled)
        count_query = count_query.where(HealthPlaybookModel.is_enabled == is_enabled)
    
    # Get total count
    total_result = await db.execute(count_query)
    total = total_result.scalar()
    
    # Apply pagination
    offset = (page - 1) * page_size
    query = query.order_by(HealthPlaybookModel.updated_at.desc()).offset(offset).limit(page_size)
    
    result = await db.execute(query)
    items = result.scalars().all()
    
    return HealthPlaybookList(items=items, total=total, page=page, page_size=page_size)


@router.get("/{playbook_id}", response_model=HealthPlaybook)
async def get_health_playbook(
    playbook_id: int,
    tenant_id: str = "default",
    db: AsyncSession = Depends(get_db)
):
    """Get a specific health playbook by ID."""
    result = await db.execute(
        select(HealthPlaybookModel).where(
            HealthPlaybookModel.id == playbook_id,
            HealthPlaybookModel.tenant_id == tenant_id
        )
    )
    playbook = result.scalar_one_or_none()
    
    if not playbook:
        raise HTTPException(status_code=404, detail="Health playbook not found")
    
    return playbook


@router.post("/", response_model=HealthPlaybook, status_code=201)
async def create_health_playbook(
    playbook: HealthPlaybookCreate,
    db: AsyncSession = Depends(get_db)
):
    """Create a new health playbook."""
    db_playbook = HealthPlaybookModel(
        playbook_id=playbook.playbook_id,
        name=playbook.name,
        version=playbook.version,
        description=playbook.description,
        category=playbook.category,
        component=playbook.component,
        product_ids=playbook.product_ids,
        os_types=playbook.os_types,
        os_versions=playbook.os_versions,
        collection_refs=playbook.collection_refs,
        parser_refs=playbook.parser_refs,
        rule_refs=playbook.rule_refs,
        execution=playbook.execution,
        deployment=playbook.deployment,
        tags=playbook.tags,
        knowledge_refs=playbook.knowledge_refs,
        created_by=playbook.created_by,
        created_date=playbook.created_date,
        tenant_id=playbook.tenant_id or "default"
    )
    
    db.add(db_playbook)
    await db.commit()
    await db.refresh(db_playbook)
    
    return db_playbook


@router.put("/{playbook_id}", response_model=HealthPlaybook)
async def update_health_playbook(
    playbook_id: int,
    playbook_update: HealthPlaybookUpdate,
    tenant_id: str = "default",
    db: AsyncSession = Depends(get_db)
):
    """Update a health playbook."""
    result = await db.execute(
        select(HealthPlaybookModel).where(
            HealthPlaybookModel.id == playbook_id,
            HealthPlaybookModel.tenant_id == tenant_id
        )
    )
    db_playbook = result.scalar_one_or_none()
    
    if not db_playbook:
        raise HTTPException(status_code=404, detail="Health playbook not found")
    
    update_data = playbook_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_playbook, field, value)
    
    await db.commit()
    await db.refresh(db_playbook)
    
    return db_playbook


@router.delete("/{playbook_id}", status_code=204)
async def delete_health_playbook(
    playbook_id: int,
    tenant_id: str = "default",
    db: AsyncSession = Depends(get_db)
):
    """Delete a health playbook."""
    result = await db.execute(
        select(HealthPlaybookModel).where(
            HealthPlaybookModel.id == playbook_id,
            HealthPlaybookModel.tenant_id == tenant_id
        )
    )
    db_playbook = result.scalar_one_or_none()
    
    if not db_playbook:
        raise HTTPException(status_code=404, detail="Health playbook not found")
    
    await db.delete(db_playbook)
    await db.commit()


@router.get("/{playbook_id}/markdown", response_class=PlainTextResponse)
async def generate_playbook_markdown(
    playbook_id: int,
    tenant_id: str = "default",
    db: AsyncSession = Depends(get_db)
):
    """Generate human-readable markdown Health Check Playbook."""
    # Get the playbook
    result = await db.execute(
        select(HealthPlaybookModel).where(
            HealthPlaybookModel.id == playbook_id,
            HealthPlaybookModel.tenant_id == tenant_id
        )
    )
    playbook = result.scalar_one_or_none()
    
    if not playbook:
        raise HTTPException(status_code=404, detail="Health playbook not found")
    
    # Fetch referenced collections (search by collection_id across all tenants for refs)
    collections = []
    for ref in (playbook.collection_refs or []):
        coll_result = await db.execute(
            select(DiagnosticCollectionModel).where(
                DiagnosticCollectionModel.collection_id.ilike(f"%{ref}%")
            )
        )
        coll = coll_result.scalar_one_or_none()
        if not coll:
            # Try matching by name as fallback
            coll_result = await db.execute(
                select(DiagnosticCollectionModel).where(
                    DiagnosticCollectionModel.name.ilike(f"%{ref}%")
                )
            )
            coll = coll_result.scalar_one_or_none()
        if coll:
            collections.append(coll)
    
    # Fetch referenced parsers
    parsers = []
    for ref in (playbook.parser_refs or []):
        parser_result = await db.execute(
            select(DiagnosticParserModel).where(
                DiagnosticParserModel.parser_id.ilike(f"%{ref}%")
            )
        )
        parser = parser_result.scalar_one_or_none()
        if not parser:
            parser_result = await db.execute(
                select(DiagnosticParserModel).where(
                    DiagnosticParserModel.name.ilike(f"%{ref}%")
                )
            )
            parser = parser_result.scalar_one_or_none()
        if parser:
            parsers.append(parser)
    
    # Fetch referenced rules
    rules = []
    for ref in (playbook.rule_refs or []):
        rule_result = await db.execute(
            select(HealthCheckRuleModel).where(
                HealthCheckRuleModel.rule_id.ilike(f"%{ref}%")
            )
        )
        rule = rule_result.scalar_one_or_none()
        if not rule:
            rule_result = await db.execute(
                select(HealthCheckRuleModel).where(
                    HealthCheckRuleModel.name.ilike(f"%{ref}%")
                )
            )
            rule = rule_result.scalar_one_or_none()
        if rule:
            rules.append(rule)
    
    # Generate Markdown
    md = generate_playbook_document(playbook, collections, parsers, rules)
    
    return PlainTextResponse(content=md, media_type="text/markdown")


def generate_playbook_document(playbook, collections, parsers, rules) -> str:
    """Generate a comprehensive markdown playbook document."""
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    md = f"""# Health Check Playbook: {playbook.name}

**Playbook ID:** `{playbook.playbook_id}`  
**Version:** {playbook.version}  
**Category:** {playbook.category}  
**Component:** {playbook.component}  
**Generated:** {now}

---

## Overview

{playbook.description}

### Applicability

| Attribute | Value |
|-----------|-------|
| **Products** | {', '.join(playbook.product_ids or ['All'])} |
| **OS Types** | {', '.join(playbook.os_types or ['All'])} |
| **OS Versions** | {playbook.os_versions or 'Any'} |

---

## Table of Contents

1. [Pre-Flight Checklist](#1-pre-flight-checklist)
2. [Data Collection Procedures](#2-data-collection-procedures)
3. [Health Check Evaluation Criteria](#3-health-check-evaluation-criteria)
4. [Pass/Fail Summary](#4-passfail-summary)
5. [Recommended Actions](#5-recommended-actions)

---

## 1. Pre-Flight Checklist

Before executing this health check playbook, verify the following:

- [ ] Device is accessible via SSH/gNMI
- [ ] Appropriate credentials are available
- [ ] Maintenance window scheduled (if remediation may be needed)
- [ ] Baseline data available for comparison

"""
    
    # Data Collection Procedures
    md += "## 2. Data Collection Procedures\n\n"
    md += "Execute the following commands/queries to collect diagnostic data.\n\n"
    
    if collections:
        for i, coll in enumerate(collections, 1):
            md += f"### 2.{i}. {coll.name}\n\n"
            md += f"**Collection ID:** `{coll.collection_id}`\n\n"
            md += f"{coll.description.split(chr(10))[0] if coll.description else 'Collect diagnostic data.'}\n\n"
            
            coll_items = coll.collections or []
            for j, item in enumerate(coll_items, 1):
                item_type = item.get('type', 'cli')
                item_name = item.get('name', f'Item {j}')
                
                md += f"#### Step 2.{i}.{j}: {item_name}\n\n"
                
                if item_type == 'cli':
                    cli = item.get('cli', {})
                    md += f"**Type:** CLI Command\n\n"
                    md += f"```bash\n{cli.get('command', 'N/A')}\n```\n\n"
                    if cli.get('parser_ref'):
                        md += f"**Parser:** `{cli.get('parser_ref')}`\n\n"
                
                elif item_type == 'script':
                    script = item.get('script', {})
                    md += f"**Type:** Python Script\n\n"
                    md += f"Execute the following script to collect data:\n\n"
                    md += f"```python\n{script.get('source', '# Script not available')[:500]}{'...' if len(script.get('source', '')) > 500 else ''}\n```\n\n"
                    md += f"**Timeout:** {script.get('timeout', 60)} seconds\n\n"
                
                elif item_type in ('gnmi_get', 'gnmi_subscribe'):
                    gnmi = item.get('gnmi', {})
                    md += f"**Type:** gNMI {'GET' if item_type == 'gnmi_get' else 'SUBSCRIBE'}\n\n"
                    md += f"**Path:** `{gnmi.get('path', 'N/A')}`\n\n"
                    md += f"**Origin:** {gnmi.get('origin', 'openconfig')}\n\n"
                
                elif item_type == 'config':
                    md += f"**Type:** Configuration Check\n\n"
                    config = item.get('config', {})
                    md += f"```json\n{str(config)[:300]}\n```\n\n"
                
                output = item.get('output', {})
                if output:
                    md += f"**Expected Output Format:** {output.get('format', 'text')}\n\n"
            
            md += "---\n\n"
    else:
        md += "_No data collection procedures defined._\n\n"
    
    # Health Check Evaluation Criteria
    md += "## 3. Health Check Evaluation Criteria\n\n"
    md += "Apply the following rules to evaluate collected data.\n\n"
    
    if rules:
        for i, rule in enumerate(rules, 1):
            severity_emoji = {'CRITICAL': '🔴', 'MAJOR': '🟠', 'WARNING': '🟡', 'INFO': '🔵'}.get(rule.severity, '⚪')
            
            md += f"### 3.{i}. {rule.name}\n\n"
            md += f"**Rule ID:** `{rule.rule_id}`  \n"
            md += f"**Severity:** {severity_emoji} {rule.severity}  \n\n"
            md += f"{rule.description}\n\n"
            
            # Conditions
            conditions = rule.conditions or []
            if conditions:
                md += "#### Evaluation Criteria\n\n"
                md += "| Condition | Type | Pass Criteria | Fail Criteria |\n"
                md += "|-----------|------|---------------|---------------|\n"
                
                for cond in conditions:
                    cond_name = cond.get('name', 'Unnamed')
                    eval_info = cond.get('eval', {})
                    eval_type = eval_info.get('type', 'threshold')
                    result = cond.get('result', {})
                    healthy = result.get('healthy', 'Normal')
                    unhealthy = result.get('unhealthy', 'Abnormal')
                    
                    # Format criteria based on type
                    if eval_type == 'threshold':
                        threshold = eval_info.get('threshold', {})
                        field = threshold.get('field', 'value')
                        op = threshold.get('operator', '<')
                        val = threshold.get('value', 0)
                        unit = threshold.get('unit', '')
                        criteria = f"`{field}` {op} {val} {unit}"
                    elif eval_type == 'range':
                        range_info = eval_info.get('range', {})
                        criteria = f"{range_info.get('field', 'value')} in [{range_info.get('min', 0)}, {range_info.get('max', 100)}]"
                    elif eval_type == 'pattern':
                        criteria = "Pattern match"
                    else:
                        criteria = eval_type
                    
                    md += f"| {cond_name} | {eval_type} | {healthy} | {unhealthy} |\n"
                
                md += "\n"
            
            # Actions
            actions = rule.actions or []
            if actions:
                md += "#### Actions on Failure\n\n"
                for action in actions:
                    action_type = action.get('type', 'alert')
                    trigger = action.get('trigger', 'unhealthy')
                    md += f"- **{action_type.capitalize()}** when `{trigger}`: "
                    
                    if action_type == 'alert':
                        md += f"Generate alert (Severity: {action.get('alert', {}).get('severity', 'WARNING')})\n"
                    elif action_type == 'escalate':
                        md += f"Escalate to {action.get('escalate', {}).get('type', 'team')}\n"
                    elif action_type == 'remediate':
                        md += f"Execute workflow `{action.get('remediate', {}).get('workflow_ref', 'N/A')}`\n"
                    elif action_type == 'collect_more':
                        md += f"Collect additional data using `{action.get('collect_more', {}).get('collection_list_ref', 'N/A')}`\n"
                    else:
                        md += f"{action_type}\n"
                
                md += "\n"
            
            md += "---\n\n"
    else:
        md += "_No health check rules defined._\n\n"
    
    # Pass/Fail Summary
    md += "## 4. Pass/Fail Summary\n\n"
    md += "Use this checklist to record health check results:\n\n"
    md += "| Check | Status | Notes |\n"
    md += "|-------|--------|-------|\n"
    
    for rule in rules:
        md += f"| {rule.name} | ☐ Pass / ☐ Fail | |\n"
    
    if not rules:
        md += "| _No checks defined_ | N/A | |\n"
    
    md += "\n**Overall Health Status:** ☐ HEALTHY / ☐ DEGRADED / ☐ UNHEALTHY\n\n"
    
    # Recommended Actions
    md += "## 5. Recommended Actions\n\n"
    md += "Based on the health check results, take the following actions:\n\n"
    md += "### If All Checks Pass\n"
    md += "- Document the healthy state for baseline comparison\n"
    md += "- Schedule next proactive health check\n"
    md += "- No immediate action required\n\n"
    
    md += "### If Any Check Fails\n"
    md += "1. Review the specific failure condition and collected data\n"
    md += "2. Consult associated remediation guides\n"
    md += "3. Open a support case if issue cannot be resolved\n"
    md += "4. Document the issue and resolution for knowledge base\n\n"
    
    # Footer
    md += "---\n\n"
    md += "## Document Information\n\n"
    md += f"| Attribute | Value |\n"
    md += f"|-----------|-------|\n"
    md += f"| Playbook ID | `{playbook.playbook_id}` |\n"
    md += f"| Version | {playbook.version} |\n"
    md += f"| Created By | {playbook.created_by or 'CX Health Intelligence Team'} |\n"
    md += f"| Created Date | {playbook.created_date or 'N/A'} |\n"
    md += f"| Generated | {now} |\n\n"
    
    if playbook.tags:
        md += f"**Tags:** {', '.join(playbook.tags)}\n\n"
    
    if playbook.knowledge_refs:
        md += "**References:**\n"
        for ref in playbook.knowledge_refs:
            md += f"- {ref}\n"
    
    return md
