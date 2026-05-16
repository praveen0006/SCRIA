from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
from agents.graph import create_scria_graph
from agents.state import AgentState
import os

app = FastAPI(title="Supply Chain Risk Intelligence Agent (SCRIA)")
scria_graph = create_scria_graph()

# Mount static files
app.mount("/static", StaticFiles(directory="static"), name="static")

class ProcessRequest(BaseModel):
    query: str
    logistics_mode: str
    origin: str = ""
    destination: str = ""
    use_offline: bool = False

@app.get("/")
async def root():
    return FileResponse(os.path.join("static", "index.html"))

from utils.memory import query_historical_memory

@app.get("/history")
async def get_history():
    try:
        # Get all historical data
        data = query_historical_memory()
        # Convert to list of dicts
        history = [
            {"id": r[0], "event": r[1], "location": r[2], "impact": r[3], "mitigation": r[4], "effectiveness": r[5]}
            for r in data
        ]
        return history
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/process")
async def process_query(request: ProcessRequest):
    try:
        from utils.llm import get_llm_with_info
        _, origin = get_llm_with_info(force_offline=request.use_offline)
        initial_state = {
            "query": request.query,
            "logistics_mode": request.logistics_mode,
            "origin": request.origin,
            "destination": request.destination,
            "completed_tasks": [],
            "force_offline": request.use_offline # Passing this to the state for nodes to use if needed
        }
        result = scria_graph.invoke(initial_state)
        # Handle cases where result might be a LangGraph state or a simple dict
        if isinstance(result, dict):
            result["intelligence_origin"] = origin
        return result
    except Exception as e:
        import traceback
        print(f"ERROR in /process: {e}")
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
