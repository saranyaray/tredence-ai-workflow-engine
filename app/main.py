# app/main.py
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Dict, Any

# main.py
from app.workflows import register_default_tools, create_summarization_workflow
from app.engine import WorkflowEngine, GraphDefinition

app = FastAPI(title="Simple Workflow Engine")

engine = WorkflowEngine()
register_default_tools(engine)
default_graph_id = create_summarization_workflow(engine)

class CreateGraphRequest(BaseModel):
    graph: GraphDefinition

class CreateGraphResponse(BaseModel):
    graph_id: str

class RunGraphRequest(BaseModel):
    graph_id: str
    initial_state: Dict[str, Any]

class RunGraphResponse(BaseModel):
    run_id: str
    final_state: Dict[str, Any]
    log: Any

class RunStateResponse(BaseModel):
    run_id: str
    graph_id: str
    current_node: Any
    state: Dict[str, Any]
    finished: bool

@app.post("/graph/create", response_model=CreateGraphResponse)
def create_graph(req: CreateGraphRequest):
    graph_id = engine.create_graph(req.graph)
    return CreateGraphResponse(graph_id=graph_id)

@app.post("/graph/run", response_model=RunGraphResponse)
def run_graph(req: RunGraphRequest):
    try:
        run_id = engine.start_run(req.graph_id, req.initial_state)
        run_state = engine.run_to_completion(run_id)
        return RunGraphResponse(
            run_id=run_id,
            final_state=run_state.state,
            log=run_state.log,
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.get("/graph/state/{run_id}", response_model=RunStateResponse)
def get_run_state(run_id: str):
    try:
        run_state = engine.get_run_state(run_id)
        return RunStateResponse(
            run_id=run_state.run_id,
            graph_id=run_state.graph_id,
            current_node=run_state.current_node,
            state=run_state.state,
            finished=run_state.finished,
        )
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))

@app.get("/example/default_graph_id")
def get_default_graph_id():
    return {"graph_id": default_graph_id}
