"""LangGraph StateGraph definition: node wiring and approval interrupts.

Owns the pipeline order (ingest -> doc_writer -> test_gen -> codegen) and
where execution pauses for human approval via LangGraph interrupts.
"""
