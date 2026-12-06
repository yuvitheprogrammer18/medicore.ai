# ai-assistant/

Role-aware, multimodal, action-proposing assistant (RAG + tools).
Planned layout: `assistant/{prompts,guardrails,rag,knowledge_base,tools}`, `agent.py`, `evals/`.

Rules: never diagnose, never prescribe, never reveal another patient's data; every write is a proposal the user approves.
