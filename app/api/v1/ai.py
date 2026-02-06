"""
AI Copilot API endpoints.
"""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional, Dict, Any, List

from app.services.ai_service import generate_response, check_llm_status

router = APIRouter(prefix="/ai", tags=["AI Copilot"])


class ChatMessage(BaseModel):
    """A single chat message."""
    role: str  # "user" or "assistant"
    content: str


class ChatRequest(BaseModel):
    """Request body for AI chat."""
    message: str
    context: Optional[Dict[str, Any]] = None  # Current IC content being edited
    history: Optional[List[ChatMessage]] = None  # Conversation history


class ChatResponse(BaseModel):
    """Response from AI chat."""
    response: str
    provider: str
    model: Optional[str] = None


class LLMStatus(BaseModel):
    """LLM availability status."""
    provider: str
    available: bool
    model: Optional[str] = None
    error: Optional[str] = None


@router.post("/chat", response_model=ChatResponse)
async def chat_with_copilot(request: ChatRequest):
    """
    Send a message to the IC Copilot and get an AI-generated response.
    
    The context parameter can include current IC fields like:
    - name: Current IC name
    - description: Current description
    - severity: Current severity level
    - component: Component type
    - conditions: Event conditions
    
    The history parameter can include previous messages for context continuity.
    """
    # Convert history to the format expected by the AI service
    history_formatted = None
    if request.history:
        history_formatted = [
            {"role": msg.role, "content": msg.content}
            for msg in request.history
        ]
    
    try:
        response = await generate_response(
            user_message=request.message,
            context=request.context,
            conversation_history=history_formatted
        )
        
        status = await check_llm_status()
        
        return ChatResponse(
            response=response,
            provider=status["provider"],
            model=status.get("model")
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"AI service error: {str(e)}")


@router.get("/status", response_model=LLMStatus)
async def get_llm_status():
    """
    Check the status of the configured LLM provider.
    
    Returns information about which LLM is configured and whether it's available.
    """
    status = await check_llm_status()
    return LLMStatus(**status)


@router.get("/models")
async def list_available_models():
    """
    List available LLM models from the configured provider.
    """
    from app.services.ai_service import OLLAMA_URL, LLM_PROVIDER, OLLAMA_MODEL
    import httpx
    
    models = []
    current_model = OLLAMA_MODEL
    
    if LLM_PROVIDER == "ollama":
        try:
            async with httpx.AsyncClient(timeout=5.0) as client:
                response = await client.get(f"{OLLAMA_URL}/api/tags")
                if response.status_code == 200:
                    data = response.json()
                    for model in data.get("models", []):
                        name = model.get("name", "")
                        size = model.get("size", 0)
                        size_gb = round(size / (1024**3), 1) if size else 0
                        models.append({
                            "name": name,
                            "size": f"{size_gb}GB" if size_gb else "Unknown",
                            "provider": "ollama"
                        })
        except Exception as e:
            print(f"Error listing Ollama models: {e}")
    
    return {
        "provider": LLM_PROVIDER,
        "current_model": current_model,
        "models": models
    }


@router.post("/switch-model")
async def switch_model(model_name: str):
    """
    Switch to a different LLM model.
    Note: This updates the runtime model selection but doesn't persist across restarts.
    """
    import app.services.ai_service as ai_service
    
    # Validate model exists
    try:
        import httpx
        async with httpx.AsyncClient(timeout=5.0) as client:
            response = await client.get(f"{ai_service.OLLAMA_URL}/api/tags")
            if response.status_code == 200:
                data = response.json()
                model_names = [m.get("name", "") for m in data.get("models", [])]
                if model_name not in model_names:
                    raise HTTPException(status_code=400, detail=f"Model {model_name} not found")
    except httpx.RequestError as e:
        raise HTTPException(status_code=500, detail=f"Cannot connect to Ollama: {e}")
    
    # Update the model
    ai_service.OLLAMA_MODEL = model_name
    
    return {"success": True, "model": model_name}


@router.post("/improve-description")
async def improve_description(
    description: str,
    style: str = "clearer"  # clearer, shorter, detailed
):
    """
    Quick endpoint to improve a description.
    
    Styles:
    - clearer: Make the description clearer and more professional
    - shorter: Make it more concise
    - detailed: Add more technical detail
    """
    prompts = {
        "clearer": f"Improve this fault description to be clearer and more professional. Return ONLY the improved description, nothing else:\n\n{description}",
        "shorter": f"Make this fault description more concise while keeping essential information. Return ONLY the shortened description, nothing else:\n\n{description}",
        "detailed": f"Add more technical detail to this fault description for network engineers. Return ONLY the improved description, nothing else:\n\n{description}"
    }
    
    prompt = prompts.get(style, prompts["clearer"])
    
    try:
        response = await generate_response(prompt)
        return {"improved_description": response.strip()}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/suggest-severity")
async def suggest_severity(description: str, name: Optional[str] = None):
    """
    Suggest an appropriate severity level based on the fault description.
    """
    context = f"Fault Name: {name}\n" if name else ""
    context += f"Description: {description}"
    
    prompt = f"""Based on this fault information, recommend the most appropriate severity level.
Choose from: CRITICAL, MAJOR, WARNING, MINOR

{context}

Respond with just the severity level and a one-sentence explanation."""

    try:
        response = await generate_response(prompt)
        return {"suggestion": response.strip()}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/generate-regex")
async def generate_regex(description: str, event_type: str = "syslog"):
    """
    Generate a regex pattern for fault detection based on the description.
    """
    prompt = f"""Generate a regex pattern to detect this fault in {event_type} messages.

Fault description: {description}

Provide:
1. The regex pattern
2. A sample message that would match
3. Brief explanation of the pattern

Format your response clearly with these three sections."""

    try:
        response = await generate_response(prompt)
        return {"suggestion": response.strip()}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
