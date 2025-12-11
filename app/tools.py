# app/tools.py
from typing import Dict, Any

def split_text_into_chunks(state: Dict[str, Any]) -> Dict[str, Any]:
    text = state.get("text", "")
    max_chunk_size = state.get("max_chunk_size", 100)
    chunks = [text[i:i + max_chunk_size] for i in range(0, len(text), max_chunk_size)]
    return {"chunks": chunks}

def generate_summaries(state: Dict[str, Any]) -> Dict[str, Any]:
    chunks = state.get("chunks", [])
    summaries = []
    for c in chunks:
        summaries.append(c[:50].strip())
    return {"summaries": summaries}

def merge_summaries(state: Dict[str, Any]) -> Dict[str, Any]:
    summaries = state.get("summaries", [])
    merged = " ".join(summaries)
    return {"merged_summary": merged}

def refine_final_summary(state: Dict[str, Any]) -> Dict[str, Any]:
    merged = state.get("merged_summary", "")
    target_len = state.get("target_length", 200)
    refined = merged[:target_len].strip()
    return {
        "final_summary": refined,
        "summary_length": len(refined),
    }
