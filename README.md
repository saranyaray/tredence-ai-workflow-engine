# Simple Workflow Engine (FastAPI)

This is a small backend project for the AI Engineering internship assignment. It implements a tiny workflow engine with nodes, edges, shared state, and a sample summarization workflow (split → summarize → merge → refine).

## How to run

1. Create a virtual environment and install requirements:

pip install -r requirements.txt

text

2. Start the FastAPI server:

uvicorn app.main:app --reload

text

3. Open the docs in your browser:

- http://127.0.0.1:8000/docs

## What the engine supports

- Nodes: Each node is a Python function that reads and updates a shared `state` dictionary.
- State: A dictionary that flows from one node to the next.
- Edges: A simple mapping `node_name -> next_node_name`.
- Branching: You can customize tools to modify state and choose next nodes based on values.
- Looping: Simple loop using `loop_node`, `loop_condition_key`, and `loop_condition_threshold` fields in `GraphDefinition`.
- Tool registry: Tools are registered once in code and referenced by name in graph definitions.
- FastAPI APIs:
  - `POST /graph/create`
  - `POST /graph/run`
  - `GET /graph/state/{run_id}`

## Example workflow

The included sample is Option B: Summarization + Refinement:

1. Split text into chunks.
2. Generate small summaries of each chunk.
3. Merge summaries into one text.
4. Refine the final summary.
5. Loop on refinement until the summary length is under a limit.

## With more time

- Add async support for long-running tools.
- Persist graphs and runs in a real database instead of memory.
- Add a WebSocket endpoint to stream logs step-by-step.
- Add authentication and more robust error handling.
9. How to test it (quick)
After running uvicorn, go to /docs and:

Call GET /example/default_graph_id and copy the graph_id.

Call POST /graph/run with JSON like:

json
{
  "graph_id": "THE_ID_YOU_GOT",
  "initial_state": {
    "text": "Very long text you want to summarize...",
    "max_chunk_size": 80,
    "target_length": 150
  }
}
You will get back final_state with final_summary and summary_length, plus an execution log.​


