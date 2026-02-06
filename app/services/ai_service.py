"""
AI Service for IC Copilot functionality.
Supports multiple LLM backends: Ollama (local), Groq (free API), OpenAI.
"""

import os
import httpx
from typing import Optional, Dict, Any
import json

# Configuration - can be overridden via environment variables
LLM_PROVIDER = os.getenv("LLM_PROVIDER", "ollama")  # ollama, groq, openai
OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "mistral:latest")  # Using installed model
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
GROQ_MODEL = os.getenv("GROQ_MODEL", "llama-3.1-8b-instant")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-3.5-turbo")


# Base system prompt for IC Copilot
IC_COPILOT_BASE_PROMPT = """You are an IC Copilot assistant for the ODIS (Operational Data Intelligence System) platform. 
You help users create and modify Intelligence Content (IC) for network fault management on Cisco devices (IOS-XR, NX-OS, etc.).

CRITICAL FORMATTING RULES:
1. ONLY suggest values for fields defined in the schema provided
2. Format each field value in double quotes on its own line
3. Use the EXACT field names from the schema
4. Follow the field type constraints (enums, formats, etc.)

Example format:
field_name: "value"
another_field: "another value"

Be concise. Only output field values that are relevant to the user's request."""


def build_schema_prompt(schema: dict) -> str:
    """Build a schema-specific prompt section."""
    if not schema:
        return ""
    
    prompt = f"\n\nYou are currently helping with a {schema.get('type', 'IC')}.\n"
    prompt += "SCHEMA - Only use these fields:\n"
    
    fields = schema.get('fields', {})
    for field_name, field_info in fields.items():
        if isinstance(field_info, dict):
            field_type = field_info.get('type', 'string')
            required = '(required)' if field_info.get('required') else '(optional)'
            
            if field_type == 'enum':
                values = field_info.get('values', [])
                prompt += f"- {field_name}: one of {values} {required}\n"
            elif field_info.get('format'):
                prompt += f"- {field_name}: {field_type}, format: {field_info['format']} {required}\n"
            else:
                desc = field_info.get('description', '')
                example = field_info.get('example', '')
                prompt += f"- {field_name}: {field_type}"
                if desc:
                    prompt += f" - {desc}"
                if example:
                    prompt += f" (e.g., {example})"
                prompt += f" {required}\n"
    
    prompt += "\nResponse format - use exact field names with values in quotes:\n"
    # Show example for key fields
    example_fields = ['name', 'severity', 'description', 'title', 'overview']
    for field in example_fields:
        if field in fields:
            prompt += f'{field}: "your suggested value here"\n'
    
    return prompt


def get_system_prompt(context: dict = None) -> str:
    """Get the full system prompt, optionally with schema information."""
    prompt = IC_COPILOT_BASE_PROMPT
    
    if context and '_schema' in context:
        prompt += build_schema_prompt(context['_schema'])
    
    return prompt


async def generate_response(
    user_message: str,
    context: Optional[Dict[str, Any]] = None,
    conversation_history: Optional[list] = None
) -> str:
    """
    Generate a response from the configured LLM.
    
    Args:
        user_message: The user's message/command
        context: Optional context about current IC being edited (name, description, etc.)
        conversation_history: Optional list of previous messages
    
    Returns:
        The LLM's response string
    """
    # Get schema-aware system prompt
    system_prompt = get_system_prompt(context)
    
    # Build the full prompt with context (excluding internal fields)
    full_prompt = user_message
    if context:
        # Filter out internal fields starting with _
        visible_context = {k: v for k, v in context.items() if not k.startswith('_') and v}
        if visible_context:
            context_str = "\n".join([f"{k}: {v}" for k, v in visible_context.items()])
            full_prompt = f"Current IC Content:\n{context_str}\n\nUser Request: {user_message}"
    
    try:
        if LLM_PROVIDER == "ollama":
            return await _call_ollama(full_prompt, conversation_history, system_prompt)
        elif LLM_PROVIDER == "groq":
            return await _call_groq(full_prompt, conversation_history, system_prompt)
        elif LLM_PROVIDER == "openai":
            return await _call_openai(full_prompt, conversation_history, system_prompt)
        else:
            return _fallback_response(user_message, context)
    except Exception as e:
        print(f"LLM Error: {e}")
        return _fallback_response(user_message, context)


async def _call_ollama(prompt: str, history: Optional[list] = None, system_prompt: str = None) -> str:
    """Call Ollama local LLM."""
    messages = [{"role": "system", "content": system_prompt or IC_COPILOT_BASE_PROMPT}]
    
    if history:
        messages.extend(history)
    
    messages.append({"role": "user", "content": prompt})
    
    async with httpx.AsyncClient(timeout=60.0) as client:
        response = await client.post(
            f"{OLLAMA_URL}/api/chat",
            json={
                "model": OLLAMA_MODEL,
                "messages": messages,
                "stream": False
            }
        )
        
        if response.status_code == 200:
            data = response.json()
            return data.get("message", {}).get("content", "I couldn't generate a response.")
        else:
            raise Exception(f"Ollama error: {response.status_code}")


async def _call_groq(prompt: str, history: Optional[list] = None, system_prompt: str = None) -> str:
    """Call Groq API (free tier available)."""
    if not GROQ_API_KEY:
        raise Exception("GROQ_API_KEY not configured")
    
    messages = [{"role": "system", "content": system_prompt or IC_COPILOT_BASE_PROMPT}]
    
    if history:
        messages.extend(history)
    
    messages.append({"role": "user", "content": prompt})
    
    async with httpx.AsyncClient(timeout=30.0) as client:
        response = await client.post(
            "https://api.groq.com/openai/v1/chat/completions",
            headers={
                "Authorization": f"Bearer {GROQ_API_KEY}",
                "Content-Type": "application/json"
            },
            json={
                "model": GROQ_MODEL,
                "messages": messages,
                "max_tokens": 1024,
                "temperature": 0.7
            }
        )
        
        if response.status_code == 200:
            data = response.json()
            return data["choices"][0]["message"]["content"]
        else:
            raise Exception(f"Groq error: {response.status_code}")


async def _call_openai(prompt: str, history: Optional[list] = None, system_prompt: str = None) -> str:
    """Call OpenAI API."""
    if not OPENAI_API_KEY:
        raise Exception("OPENAI_API_KEY not configured")
    
    messages = [{"role": "system", "content": system_prompt or IC_COPILOT_BASE_PROMPT}]
    
    if history:
        messages.extend(history)
    
    messages.append({"role": "user", "content": prompt})
    
    async with httpx.AsyncClient(timeout=30.0) as client:
        response = await client.post(
            "https://api.openai.com/v1/chat/completions",
            headers={
                "Authorization": f"Bearer {OPENAI_API_KEY}",
                "Content-Type": "application/json"
            },
            json={
                "model": OPENAI_MODEL,
                "messages": messages,
                "max_tokens": 1024,
                "temperature": 0.7
            }
        )
        
        if response.status_code == 200:
            data = response.json()
            return data["choices"][0]["message"]["content"]
        else:
            raise Exception(f"OpenAI error: {response.status_code}")


def _fallback_response(message: str, context: Optional[Dict] = None) -> str:
    """Fallback responses when LLM is not available."""
    lower = message.lower()
    
    if 'improve' in lower or 'better' in lower:
        if context and context.get('description'):
            desc = context['description']
            return f"""Here's an improved description:

"{desc} This condition requires immediate attention to prevent service degradation. Recommended actions include verifying system health metrics and initiating the associated remediation workflow."

I've added context about urgency and recommended actions. Would you like me to adjust anything?"""
        return "Please provide the current IC content (description, name, etc.) so I can suggest specific improvements."
    
    if 'shorter' in lower or 'concise' in lower:
        if context and context.get('description'):
            # Shorten to first sentence
            desc = context['description']
            short = desc.split('.')[0] + '.' if '.' in desc else desc
            return f"""Here's a more concise version:

"{short}"

This captures the essential information while being more scannable."""
        return "Please provide the description you'd like me to shorten."
    
    if 'severity' in lower:
        if context and context.get('description'):
            desc = context['description'].lower()
            if any(word in desc for word in ['critical', 'failure', 'down', 'loss']):
                return "Based on the description mentioning potential failure/loss, I recommend **CRITICAL** severity."
            elif any(word in desc for word in ['degraded', 'warning', 'threshold']):
                return "Based on the description, I recommend **MAJOR** severity as it indicates degradation but not complete failure."
            else:
                return "Based on the description, I recommend **WARNING** severity for monitoring purposes."
        return "Please provide the fault description so I can recommend an appropriate severity level."
    
    if 'regex' in lower or 'pattern' in lower:
        return """Here are some common regex patterns for fault detection:

**Syslog patterns:**
- `PKT_INFRA-FM-\\d+-FAULT.*` - General fault messages
- `.*CRITICAL.*voltage.*alarm.*` - Voltage-related critical alarms
- `.*temperature.*exceed.*threshold.*` - Temperature threshold alerts

**OID patterns for SNMP:**
- `1.3.6.1.4.1.9.9.*` - Cisco enterprise MIB

Would you like me to create a specific pattern for your use case?"""
    
    if 'help' in lower:
        return """I can help you with:

• **Improve descriptions** - "improve this description" or "make it clearer"
• **Adjust length** - "make it shorter" or "add more detail"  
• **Severity recommendations** - "what severity should this be?"
• **Regex patterns** - "suggest a regex pattern for this fault"
• **Tags** - "suggest relevant tags"
• **Review** - "review this IC and suggest improvements"

Just describe what you need, and I'll help!"""
    
    return """I'm here to help with your IC content! You can ask me to:
- Improve or rewrite descriptions
- Suggest appropriate severity levels
- Create regex patterns for fault detection
- Review and enhance your IC

What would you like me to help with?"""


async def check_llm_status() -> Dict[str, Any]:
    """Check if the configured LLM is available."""
    status = {
        "provider": LLM_PROVIDER,
        "available": False,
        "model": None,
        "error": None
    }
    
    try:
        if LLM_PROVIDER == "ollama":
            status["model"] = OLLAMA_MODEL
            async with httpx.AsyncClient(timeout=5.0) as client:
                response = await client.get(f"{OLLAMA_URL}/api/tags")
                if response.status_code == 200:
                    models = response.json().get("models", [])
                    model_names = [m.get("name", "") for m in models]
                    if any(OLLAMA_MODEL in name for name in model_names):
                        status["available"] = True
                    else:
                        status["error"] = f"Model {OLLAMA_MODEL} not found. Available: {model_names}"
                else:
                    status["error"] = "Ollama server not responding"
        elif LLM_PROVIDER == "groq":
            status["model"] = GROQ_MODEL
            status["available"] = bool(GROQ_API_KEY)
            if not GROQ_API_KEY:
                status["error"] = "GROQ_API_KEY not set"
        elif LLM_PROVIDER == "openai":
            status["model"] = OPENAI_MODEL
            status["available"] = bool(OPENAI_API_KEY)
            if not OPENAI_API_KEY:
                status["error"] = "OPENAI_API_KEY not set"
    except Exception as e:
        status["error"] = str(e)
    
    return status
