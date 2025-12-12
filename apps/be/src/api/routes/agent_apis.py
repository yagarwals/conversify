"""Agent API endpoints for Q&A with Azure OpenAI."""
from fastapi import APIRouter, Request, HTTPException
from src.agent import ask_agent
from src.core.seed_prompts import load_seed_prompts, add_seed_prompt


router = APIRouter(prefix="/api/agent", tags=["agent"])

@router.get("/prompts")
async def get_seed_prompts():
    """Get the list of available seed prompts."""
    return {"prompts": load_seed_prompts()}

@router.post("/prompts")
async def create_seed_prompt(request: Request):
    """Create a new seed prompt."""
    try:
        data = await request.json()
        title = data.get("title")
        content = data.get("content")
        
        if not title or not content:
            raise HTTPException(status_code=400, detail="Title and content are required")
            
        new_prompt = add_seed_prompt(title, content)
        return {"status": "success", "prompt": new_prompt}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/ask")
async def ask_question(request: Request):
    """Ask the agent a question using Azure OpenAI."""
    try:
        request_data = await request.json()
        question = request_data.get("question")
        system_prompt = request_data.get("system_prompt")
        
        answer = await ask_agent(question=question, system_prompt=system_prompt)
        
        return {
            "question": question,
            "answer": answer,
            "status": "success"
        }
    except Exception as e:
        return {
            "question": request_data.get("question"),
            "answer": f"Error: {str(e)}",
            "status": "error"
        }

