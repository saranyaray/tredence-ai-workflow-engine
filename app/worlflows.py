# app/workflows.py
from .engine import WorkflowEngine, GraphDefinition

def register_default_tools(engine: WorkflowEngine):
    from .tools import (
        split_text_into_chunks,
        generate_summaries,
        merge_summaries,
        refine_final_summary,
    )

    engine.register_tool("split_text", split_text_into_chunks)
    engine.register_tool("generate_summaries", generate_summaries)
    engine.register_tool("merge_summaries", merge_summaries)
    engine.register_tool("refine_summary", refine_final_summary)

def create_summarization_workflow(engine: WorkflowEngine) -> str:
    graph_def = GraphDefinition(
        nodes={
            "split": "split_text",
            "summarize": "generate_summaries",
            "merge": "merge_summaries",
            "refine": "refine_summary",
        },
        edges={
            "split": "summarize",
            "summarize": "merge",
            "merge": "refine",
            "refine": None,
        },
        start_node="split",
        loop_node="refine",
        loop_condition_key="summary_length",
        loop_condition_threshold=250,
    )
    return engine.create_graph(graph_def)
