# Demand Evidence

## Selected problem
- Candidate: `LangChain tool-call sanitizer`
- Lane: `Python/AI`
- Primary source: `https://github.com/langchain-ai/langchain/issues/35782`

## Why this demand was worth building
- The failure mode is silent data loss: one malformed sibling can cause valid calls in the same batch to disappear.
- The issue repeats across nearby streaming/tool-call assembly bugs, not just one isolated report.
- The problem maps cleanly to a local replay tool, so the repo can prove value without hosted dependencies.

## Repeated-signal context carried into the repo
- malformed sibling drops full batch: `langchain-ai/langchain#35782`
- partial args can be parsed too early: `langchain-ai/langchain#35514`
- chunk grouping can drift across stream events: `langchain-ai/langchain#32562`
- malformed calls need explicit invalid handling: `langchain-ai/langchain#33504`
