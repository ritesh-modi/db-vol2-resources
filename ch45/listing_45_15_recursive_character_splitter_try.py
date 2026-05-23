"""
Chapter 45, Listing 45.15 - Recursive character splitter. Try separators largest to smallest.

Extracted from the chapter generator script.
Deploy / run inside a Databricks workspace; outside Databricks the
_runtime shim provides local fallbacks so this file still imports.

TIER A: runs end-to-end with Databricks credentials set and the
chapter-level bootstrap executed first (this file runs it).

Prerequisites:
    export DATABRICKS_HOST=https://adb-<workspace-id>.<region>.azuredatabricks.net
    export DATABRICKS_TOKEN=dapi...
    pip install pyspark databricks-sdk
"""

from _setup_chapter import bootstrap
bootstrap()  # create catalogs, schemas, and sample tables this chapter uses


# Recursive character splitter. Try separators largest to smallest.
# This is the algorithm every major RAG library uses.

def chunk_recursive(text: str,
                    chunk_size: int = 2000,
                    overlap: int    = 200,
                    separators: list[str] = None) -> list[str]:
    if separators is None:
        # Ordered largest unit first.
        separators = ["\n\n\n", "\n\n", "\n", ". ", " ", ""]

    def split_by(text, sep):
        if sep == "":
            return list(text)
        return [p + sep for p in text.split(sep) if p]

    def merge(splits, chunk_size, overlap):
        merged = []
        current = ""
        for s in splits:
            if len(current) + len(s) <= chunk_size:
                current += s
            else:
                if current:
                    merged.append(current)
                # Start the next chunk with a small overlap from the prior one.
                if overlap and merged:
                    tail = merged[-1][-overlap:]
                    current = tail + s
                else:
                    current = s
        if current:
            merged.append(current)
        return merged

    def recursive(text, chunk_size, overlap, sep_idx):
        if len(text) <= chunk_size:
            return [text]
        if sep_idx >= len(separators):
            return [text[i:i+chunk_size] for i in range(0, len(text), chunk_size)]
        sep = separators[sep_idx]
        parts = split_by(text, sep)
        if all(len(p) <= chunk_size for p in parts):
            return merge(parts, chunk_size, overlap)
        out = []
        for p in parts:
            out.extend(recursive(p, chunk_size, overlap, sep_idx + 1))
        return merge(out, chunk_size, overlap)

    return recursive(text, chunk_size, overlap, 0)

# The LangChain library ships an identical splitter as
# `RecursiveCharacterTextSplitter`; many teams use that directly.
