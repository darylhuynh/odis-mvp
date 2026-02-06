"""Chat API for ODIS Intelligence Assistant."""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Optional
import re
from sqlalchemy import select
from app.models.base import async_session
from app.models.fault_signature import FaultSignatureModel
from app.models.remediation_guide import RemediationGuideModel
from app.models.health_check_rule import HealthCheckRuleModel
from app.models.health_rule import HealthRuleModel

router = APIRouter(prefix="/chat", tags=["Chat"])


class ChatMessage(BaseModel):
    role: str
    content: str


class ChatQuery(BaseModel):
    query: str
    history: Optional[List[ChatMessage]] = []


class ChatResponse(BaseModel):
    response: str
    sources: Optional[List[dict]] = []
    matched_signatures: Optional[List[dict]] = []


@router.post("/query", response_model=ChatResponse)
async def query_intelligence(request: ChatQuery):
    """
    Query ODIS intelligence with natural language.
    This endpoint powers the conversational chatbot interface.
    """
    query = request.query.lower()
    response_parts = []
    sources = []
    matched_sigs = []
    
    async with async_session() as session:
        # Check for fault signature queries
        if any(kw in query for kw in ['fault', 'signature', 'alert', 'detect', 'psu', 'fan', 'optic', 'bgp', 'cpu', 'memory', 'thermal', 'voltage']):
            signatures = await search_signatures(session, query)
            if signatures:
                response_parts.append(format_signatures_response(signatures, query))
                sources.extend([{'type': 'signature', 'id': s.id, 'name': s.name} for s in signatures])
                matched_sigs = [{'id': s.id, 'name': s.name, 'severity': s.severity} for s in signatures]
        
        # Check for remediation/troubleshooting queries
        if any(kw in query for kw in ['remediation', 'troubleshoot', 'fix', 'repair', 'rma', 'replace', 'how do i', 'how to', 'steps']):
            guides = await search_remediation(session, query)
            if guides:
                response_parts.append(format_remediation_response(guides, query))
                sources.extend([{'type': 'remediation', 'id': g.id} for g in guides])
        
        # Check for health rule queries
        if any(kw in query for kw in ['health', 'check', 'monitor', 'threshold', 'baseline', 'utilization', 'rule']):
            rules = await search_health_rules(session, query)
            if rules:
                response_parts.append(format_health_rules_response(rules, query))
                sources.extend([{'type': 'health_rule', 'id': r.id, 'name': r.name} for r in rules])
        
        # Check for syslog analysis
        if any(kw in query for kw in ['syslog', 'log', 'analyze', 'match', 'pkt_infra', 'bgp-', 'fm-']):
            analysis = await analyze_syslog(session, query)
            if analysis:
                response_parts.append(analysis)
        
        # Check for severity queries
        if 'critical' in query and 'signature' in query:
            critical_sigs = await get_signatures_by_severity(session, 'CRITICAL')
            if critical_sigs:
                response_parts.append(format_severity_response(critical_sigs, 'CRITICAL'))
                matched_sigs = [{'id': s.id, 'name': s.name, 'severity': s.severity} for s in critical_sigs]
        
        # Check for listing queries
        if any(kw in query for kw in ['list', 'show', 'all', 'what do you have']):
            if 'signature' in query:
                all_sigs = await get_all_signatures(session)
                response_parts.append(format_signature_list(all_sigs))
            elif 'health' in query or 'rule' in query:
                all_rules = await get_all_health_rules(session)
                response_parts.append(format_health_rule_list(all_rules))
    
    # Generate response
    if response_parts:
        final_response = "\n\n".join(response_parts)
    else:
        final_response = generate_helpful_response(query)
    
    return ChatResponse(
        response=final_response,
        sources=sources,
        matched_signatures=matched_sigs
    )


async def search_signatures(session, query: str):
    """Search for fault signatures matching the query."""
    stmt = select(FaultSignatureModel)
    result = await session.execute(stmt)
    signatures = result.scalars().all()
    
    # Filter based on query keywords
    keywords = extract_keywords(query)
    matched = []
    
    for sig in signatures:
        score = 0
        sig_text = f"{sig.name} {sig.description} {sig.component}".lower()
        for kw in keywords:
            if kw in sig_text:
                score += 1
        if score > 0:
            matched.append((score, sig))
    
    # Sort by relevance
    matched.sort(key=lambda x: x[0], reverse=True)
    return [sig for _, sig in matched[:5]]


async def search_remediation(session, query: str):
    """Search for remediation guides matching the query."""
    stmt = select(RemediationGuideModel)
    result = await session.execute(stmt)
    guides = result.scalars().all()
    
    keywords = extract_keywords(query)
    matched = []
    
    for guide in guides:
        score = 0
        guide_text = f"{guide.overview or ''}".lower()
        for kw in keywords:
            if kw in guide_text:
                score += 1
        if score > 0:
            matched.append((score, guide))
    
    matched.sort(key=lambda x: x[0], reverse=True)
    return [guide for _, guide in matched[:3]]


async def search_health_rules(session, query: str):
    """Search for health rules matching the query."""
    # Try HealthCheckRuleModel first
    try:
        stmt = select(HealthCheckRuleModel)
        result = await session.execute(stmt)
        rules = result.scalars().all()
    except:
        # Fall back to HealthRuleModel
        stmt = select(HealthRuleModel)
        result = await session.execute(stmt)
        rules = result.scalars().all()
    
    keywords = extract_keywords(query)
    matched = []
    
    for rule in rules:
        score = 0
        rule_text = f"{rule.name} {rule.description}".lower()
        for kw in keywords:
            if kw in rule_text:
                score += 1
        if score > 0:
            matched.append((score, rule))
    
    matched.sort(key=lambda x: x[0], reverse=True)
    return [rule for _, rule in matched[:5]]


async def analyze_syslog(session, query: str):
    """Analyze a syslog message and match against signatures."""
    # Extract potential syslog from query
    syslog_patterns = [
        r'PKT_INFRA[^\s]+',
        r'BGP-\d+-[A-Z]+',
        r'OPTICS-\d+-[A-Z_]+',
        r'LC/\d+/\d+/CPU\d+',
    ]
    
    syslog_match = None
    for pattern in syslog_patterns:
        match = re.search(pattern, query, re.IGNORECASE)
        if match:
            syslog_match = match.group()
            break
    
    if not syslog_match:
        return None
    
    # Search signatures for matching patterns
    stmt = select(FaultSignatureModel)
    result = await session.execute(stmt)
    signatures = result.scalars().all()
    
    matched = []
    for sig in signatures:
        if sig.conditions:
            conditions_str = str(sig.conditions).lower()
            if syslog_match.lower() in conditions_str or any(kw in conditions_str for kw in ['voltage', 'thermal', 'fault']):
                matched.append(sig)
    
    if matched:
        response = f"**🔍 Syslog Analysis Results**\n\n"
        response += f"I found **{len(matched)}** signature(s) that may match your syslog pattern:\n\n"
        for sig in matched[:3]:
            response += f"• **{sig.name}** ({sig.severity})\n"
            response += f"  {sig.description[:150]}...\n\n"
        response += "Would you like more details on any of these signatures?"
        return response
    
    return f"I analyzed the syslog pattern `{syslog_match}` but didn't find an exact match in the current signature database. This could be a new pattern that needs a signature created."


async def get_signatures_by_severity(session, severity: str):
    """Get all signatures with a specific severity."""
    stmt = select(FaultSignatureModel).where(FaultSignatureModel.severity == severity)
    result = await session.execute(stmt)
    return result.scalars().all()


async def get_all_signatures(session):
    """Get all signatures."""
    stmt = select(FaultSignatureModel)
    result = await session.execute(stmt)
    return result.scalars().all()


async def get_all_health_rules(session):
    """Get all health rules."""
    try:
        stmt = select(HealthCheckRuleModel)
        result = await session.execute(stmt)
        return result.scalars().all()
    except:
        stmt = select(HealthRuleModel)
        result = await session.execute(stmt)
        return result.scalars().all()


def extract_keywords(query: str) -> List[str]:
    """Extract meaningful keywords from query."""
    stop_words = {'what', 'how', 'do', 'you', 'have', 'for', 'the', 'a', 'an', 'is', 'are', 'can', 'show', 'me', 'all', 'list', 'about', 'with', 'that', 'this', 'to', 'of', 'and', 'or', 'in', 'on', 'my', 'i'}
    words = re.findall(r'\b[a-zA-Z]{3,}\b', query.lower())
    return [w for w in words if w not in stop_words]


def format_signatures_response(signatures, query: str) -> str:
    """Format signature search results."""
    if not signatures:
        return "I couldn't find any fault signatures matching your query."
    
    response = f"**🔍 Found {len(signatures)} Fault Signature(s)**\n\n"
    
    for sig in signatures:
        severity_emoji = {'CRITICAL': '🔴', 'MAJOR': '🟠', 'WARNING': '🟡', 'MINOR': '🟢'}.get(sig.severity, '⚪')
        response += f"**{sig.name}** {severity_emoji} {sig.severity}\n"
        response += f"Component: `{sig.component}`\n"
        response += f"{sig.description[:200]}{'...' if len(sig.description) > 200 else ''}\n\n"
    
    return response


def format_remediation_response(guides, query: str) -> str:
    """Format remediation guide search results."""
    if not guides:
        return ""
    
    response = f"**📋 Remediation Guide(s) Found**\n\n"
    
    for guide in guides:
        response += f"{guide.overview[:300]}{'...' if len(guide.overview) > 300 else ''}\n\n"
        if guide.steps:
            response += "**Key Steps:**\n"
            steps = guide.steps if isinstance(guide.steps, list) else []
            for i, step in enumerate(steps[:3], 1):
                step_name = step.get('name', f'Step {i}') if isinstance(step, dict) else f'Step {i}'
                response += f"{i}. {step_name}\n"
            if len(steps) > 3:
                response += f"   ... and {len(steps) - 3} more steps\n"
    
    return response


def format_health_rules_response(rules, query: str) -> str:
    """Format health rules search results."""
    if not rules:
        return ""
    
    response = f"**💓 Health Check Rule(s) Found**\n\n"
    
    for rule in rules:
        response += f"**{rule.name}**\n"
        response += f"{rule.description[:200]}{'...' if len(rule.description) > 200 else ''}\n\n"
    
    return response


def format_severity_response(signatures, severity: str) -> str:
    """Format severity-filtered signature list."""
    emoji = {'CRITICAL': '🔴', 'MAJOR': '🟠', 'WARNING': '🟡', 'MINOR': '🟢'}.get(severity, '⚪')
    
    response = f"**{emoji} {severity} Severity Signatures ({len(signatures)} total)**\n\n"
    
    for sig in signatures:
        response += f"• **{sig.name}** - {sig.component}\n"
        response += f"  {sig.description[:100]}...\n\n"
    
    return response


def format_signature_list(signatures) -> str:
    """Format a list of all signatures."""
    if not signatures:
        return "No fault signatures found in the database."
    
    response = f"**📊 All Fault Signatures ({len(signatures)} total)**\n\n"
    
    by_severity = {}
    for sig in signatures:
        sev = sig.severity or 'UNKNOWN'
        if sev not in by_severity:
            by_severity[sev] = []
        by_severity[sev].append(sig)
    
    for severity in ['CRITICAL', 'MAJOR', 'WARNING', 'MINOR', 'UNKNOWN']:
        if severity in by_severity:
            emoji = {'CRITICAL': '🔴', 'MAJOR': '🟠', 'WARNING': '🟡', 'MINOR': '🟢'}.get(severity, '⚪')
            response += f"\n**{emoji} {severity}** ({len(by_severity[severity])})\n"
            for sig in by_severity[severity]:
                response += f"• {sig.name} ({sig.component})\n"
    
    return response


def format_health_rule_list(rules) -> str:
    """Format a list of all health rules."""
    if not rules:
        return "No health rules found in the database."
    
    response = f"**💓 All Health Check Rules ({len(rules)} total)**\n\n"
    
    for rule in rules:
        response += f"• **{rule.name}**\n"
    
    return response


def generate_helpful_response(query: str) -> str:
    """Generate a helpful response when no specific data is found."""
    return """I couldn't find specific information matching your query in the ODIS intelligence database.

**Here's what I can help with:**

🔍 **Fault Signatures** - Ask about specific fault types like:
• "What PSU fault signatures do you have?"
• "Show me all CRITICAL severity signatures"
• "Find signatures related to optics"

🛠️ **Remediation** - Ask about troubleshooting:
• "How do I troubleshoot a fan tray fault?"
• "What are the steps to replace a PSU?"

💓 **Health Rules** - Ask about monitoring:
• "What health rules monitor CPU?"
• "Show me memory utilization thresholds"

📋 **Syslog Analysis** - Paste a syslog message:
• "Analyze: PKT_INFRA-FM-2-FAULT_CRITICAL..."

Try rephrasing your question or use one of these examples!"""
