"""Shared LangGraph state schema passed between pipeline nodes.

Build this first - every node depends on it. Holds the source script, the
extracted IR (in / transform / out), the understanding doc, generated
tests, generated code, and any pending human feedback.
"""
