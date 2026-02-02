from __future__ import annotations

import json
import logging
import logging.handlers
import threading
import sys
import uuid
from pathlib import Path
from datetime import datetime
from typing import Optional
from dotenv import load_dotenv

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from langchain_core.messages import AIMessage, HumanMessage
from azure.monitor.opentelemetry.exporter import AzureMonitorLogExporter
from opentelemetry.sdk._logs import LoggerProvider
from opentelemetry.sdk._logs.export import BatchLogRecordProcessor
from opentelemetry.sdk._logs import LoggingHandler
from azure.data.tables import TableServiceClient
import os

# --- Project layout / sys.path setup ---
BASE_DIR = Path(__file__).resolve().parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.append(str(BASE_DIR))

load_dotenv()

# Import factory that builds your agent/db/llm
from azure_sql_agent import create_agent_from_env  # keep existing contract

# --- FastAPI app & CORS ---
app = FastAPI(title="Azure SQL LangGraph Agent (API Contract v1)")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- Lazy init for agent / db / llm ---
_agent_lock = threading.Lock()
_agent_bundle = None  # tuple(agent, db, llm, table_client)


def _build_table_client():
    storage_conn = os.getenv("AZURE_STORAGE_CONNECTION_STRING")
    table_name = os.getenv("AZURE_TABLE_NAME", "AgentLogs")
    if not storage_conn:
        logging.getLogger("azure_sql_agent_app").info(
            "AZURE_STORAGE_CONNECTION_STRING not set; Azure Table logging disabled"
        )
        return None
    try:
        ts = TableServiceClient.from_connection_string(storage_conn)
        ts.create_table_if_not_exists(table_name=table_name)
        table_client = ts.get_table_client(table_name=table_name)
        logging.getLogger("azure_sql_agent_app").info("Azure Table logging enabled (table=%s)", table_name)
        return table_client
    except Exception as exc:
        logging.getLogger("azure_sql_agent_app").exception("Failed to enable Azure Table logging: %s", exc)
        return None


def _get_agent_bundle():
    """Lazily create the agent/db/llm and return (agent, db, llm, table_client)."""
    global _agent_bundle
    if _agent_bundle is not None:
        return _agent_bundle
    with _agent_lock:
        if _agent_bundle is not None:
            return _agent_bundle
        agent, db, llm = create_agent_from_env()
        table_client = _build_table_client()
        _agent_bundle = (agent, db, llm, table_client)
        return _agent_bundle


# --- Logging setup ---
logger = logging.getLogger("azure_sql_agent_app")
# Increased default from 12 to 50 to allow multi-step workflows:
# schema check -> SQL generation -> validation -> execution -> visualization
AGENT_RECURSION_LIMIT = int(os.getenv("AGENT_RECURSION_LIMIT", "50"))

if not logger.handlers:
    fmt = logging.Formatter("%(asctime)s\t%(levelname)s\t%(message)s")
    if os.getenv("LOG_TO_FILE", "0") == "1":
        log_dir = BASE_DIR / "logs"
        log_dir.mkdir(exist_ok=True)
        file_handler = logging.handlers.RotatingFileHandler(
            log_dir / "agent.log", maxBytes=1_000_000, backupCount=5
        )
        file_handler.setFormatter(fmt)
        logger.addHandler(file_handler)
    console = logging.StreamHandler(sys.stdout)
    console.setFormatter(fmt)
    logger.addHandler(console)
    logger.setLevel(logging.INFO)
    logger.propagate = False

# --- Optional: Azure Monitor logs ---
conn_str = os.getenv("AZURE_MONITOR_CONNECTION_STRING")
if conn_str:
    try:
        lp = LoggerProvider()
        exporter = AzureMonitorLogExporter(connection_string=conn_str)
        lp.add_log_record_processor(BatchLogRecordProcessor(exporter))
        otel_handler = LoggingHandler(logger_provider=lp, level=logging.INFO)
        logger.addHandler(otel_handler)
        logger.info("Azure Monitor logging enabled")
    except Exception:
        logger.exception("Failed to enable Azure Monitor logging")
else:
    logger.info("AZURE_MONITOR_CONNECTION_STRING not set; Azure Monitor logging disabled")


# --- Request / Response models (original contract preserved) ---
class IncomingRequest(BaseModel):
    message: str
    conversationId: Optional[str] = None


class AgentResponse(BaseModel):
    message: str
    conversationId: str
    isError: bool
    errorMessage: Optional[str] = None


# --- /ask endpoint that honors the requested request/response contract ---
@app.post("/ask", response_model=AgentResponse)
def ask(payload: IncomingRequest):
    # Preserve incoming conversationId if present, else generate one
    conversation_id = payload.conversationId or str(uuid.uuid4())
    session_id = str(uuid.uuid4())  # internal session id for logging/partitioning

    try:
        agent, db, llm, table_client = _get_agent_bundle()

        # Invoke agent with HumanMessage built from payload.message
        result = agent.invoke(
            {"messages": [HumanMessage(content=payload.message)]},
            config={"recursion_limit": AGENT_RECURSION_LIMIT},
        )

        messages = result.get("messages", []) if isinstance(result, dict) else []

        # Prefer the last AIMessage in the trace (skip tool/human messages)
        ai_msg = next(
            (m for m in reversed(messages) if isinstance(m, AIMessage)),
            messages[-1] if messages else None,
        )
        answer = getattr(ai_msg, "content", str(ai_msg)) if ai_msg is not None else ""

        # Attempt to extract executed query if present in tool output
        executed_query = None
        for msg in messages:
            if hasattr(msg, "tool_calls") and getattr(msg, "tool_calls"):
                continue
            content = getattr(msg, "content", None)
            if isinstance(content, dict):
                executed_query = content.get("query") or executed_query
            elif isinstance(content, list):
                for item in content:
                    if isinstance(item, dict) and "query" in item:
                        executed_query = item["query"]
                        break

        # Structured logging
        logger.info(
            "session=%s conversation=%s question=%s executed_query=%s answer=%s",
            session_id,
            conversation_id,
            payload.message,
            executed_query,
            (answer if isinstance(answer, str) else json.dumps(answer))[:1000],
        )

        # Optional: write to Azure Table storage for audit
        if table_client:
            try:
                entity = {
                    "PartitionKey": datetime.utcnow().date().isoformat(),
                    "RowKey": session_id,
                    "ConversationId": conversation_id,
                    "Question": payload.message,
                    "Answer": answer if isinstance(answer, str) else json.dumps(answer),
                    "ExecutedQuery": executed_query or "",
                    "TimestampUtc": datetime.utcnow().isoformat(),
                }
                table_client.upsert_entity(entity)
            except Exception:
                logger.exception("session=%s failed to write to Azure Table", session_id)

        # Build the contract response
        response_payload = {
            "message": answer if isinstance(answer, str) else json.dumps(answer),
            "conversationId": conversation_id,
            "isError": False,
            "errorMessage": None,
        }
        return JSONResponse(content=response_payload, status_code=200)

    except Exception as exc:  # pragma: no cover
        logger.exception("session=%s error processing request", session_id)
        response_payload = {
            "message": "",
            "conversationId": conversation_id,
            "isError": True,
            "errorMessage": str(exc),
        }
        return JSONResponse(content=response_payload, status_code=500)


# --- health endpoint (lightweight DB check) ---
# @app.get("/healthz")
# def healthz():
#     try:
#         db.run("SELECT 1")
#         return {"status": "ok"}
#     except Exception as exc:
#         raise HTTPException(status_code=500, detail=str(exc))
