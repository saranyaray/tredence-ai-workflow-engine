# app/engine.py
from typing import Callable, Dict, Any, List, Optional
from pydantic import BaseModel
import uuid

class GraphDefinition(BaseModel):
    nodes: Dict[str, str]          # node_name -> tool_name
    edges: Dict[str, str]          # node_name -> next_node_name
    start_node: str
    loop_node: Optional[str] = None
    loop_condition_key: Optional[str] = None
    loop_condition_threshold: Optional[int] = None

class RunLogEntry(BaseModel):
    node: str
    state_snapshot: Dict[str, Any]

class RunState(BaseModel):
    run_id: str
    graph_id: str
    current_node: Optional[str]
    state: Dict[str, Any]
    log: List[RunLogEntry]
    finished: bool = False

class WorkflowEngine:
    def __init__(self):
        self.graphs: Dict[str, GraphDefinition] = {}
        self.runs: Dict[str, RunState] = {}
        self.tools: Dict[str, Callable[[Dict[str, Any]], Dict[str, Any]]] = {}

    # Tool registry
    def register_tool(self, name: str, func: Callable[[Dict[str, Any]], Dict[str, Any]]) -> None:
        self.tools[name] = func

    # Graph management
    def create_graph(self, graph_def: GraphDefinition) -> str:
        graph_id = str(uuid.uuid4())
        self.graphs[graph_id] = graph_def
        return graph_id

    # Run management
    def start_run(self, graph_id: str, initial_state: Dict[str, Any]) -> str:
        if graph_id not in self.graphs:
            raise ValueError("Graph not found")
        run_id = str(uuid.uuid4())
        graph = self.graphs[graph_id]
        run_state = RunState(
            run_id=run_id,
            graph_id=graph_id,
            current_node=graph.start_node,
            state=initial_state,
            log=[],
            finished=False,
        )
        self.runs[run_id] = run_state
        return run_id

    def get_run_state(self, run_id: str) -> RunState:
        if run_id not in self.runs:
            raise ValueError("Run not found")
        return self.runs[run_id]

    def _execute_node(self, run_state: RunState, node_name: str) -> None:
        graph = self.graphs[run_state.graph_id]
        tool_name = graph.nodes.get(node_name)
        if tool_name is None:
            raise ValueError(f"No tool mapped for node '{node_name}'")
        tool = self.tools.get(tool_name)
        if tool is None:
            raise ValueError(f"Tool '{tool_name}' not registered")

        new_state = tool(run_state.state)
        run_state.state.update(new_state)

        run_state.log.append(
            RunLogEntry(node=node_name, state_snapshot=run_state.state.copy())
        )
        run_state.current_node = node_name

    def run_to_completion(self, run_id: str) -> RunState:
        run_state = self.get_run_state(run_id)
        graph = self.graphs[run_state.graph_id]

        while not run_state.finished:
            current = run_state.current_node
            if current is None:
                run_state.finished = True
                break

            self._execute_node(run_state, current)

            if (
                graph.loop_node
                and graph.loop_condition_key
                and graph.loop_condition_threshold is not None
                and current == graph.loop_node
            ):
                value = run_state.state.get(graph.loop_condition_key, 0)
                if isinstance(value, int) and value > graph.loop_condition_threshold:
                    run_state.current_node = graph.loop_node
                    continue

            next_node = graph.edges.get(current)
            if next_node is None:
                run_state.current_node = None
                run_state.finished = True
            else:
                run_state.current_node = next_node

        return run_state
