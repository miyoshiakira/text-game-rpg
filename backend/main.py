import json
import logging
import uuid

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware

import config
from game.engine import GameEngine
from game.models import WSMessage
from rag.chat import LinaChatSession

logging.basicConfig(level=getattr(logging, config.LOG_LEVEL.upper()))
logger = logging.getLogger(__name__)

app = FastAPI(title="AI RPG Text Adventure")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Active game sessions
sessions: dict[str, GameEngine] = {}
# Active chat sessions (Lina free-talk)
chat_sessions: dict[str, LinaChatSession] = {}


@app.get("/health")
async def health():
    return {"status": "ok"}


@app.websocket("/ws/game")
async def game_websocket(websocket: WebSocket):
    await websocket.accept()
    session_id = str(uuid.uuid4())
    engine: GameEngine | None = None
    logger.info("WebSocket connected: %s", session_id)

    try:
        while True:
            raw = await websocket.receive_text()
            data = json.loads(raw)
            msg = WSMessage(**data)

            if msg.type == "start_game":
                hero_name = msg.hero_name or "勇者"
                engine = GameEngine(session_id=session_id)
                sessions[session_id] = engine

                # Send initial loading state
                await websocket.send_text(json.dumps({
                    "type": "loading",
                    "agent": "system",
                    "content": "ゲームを初期化しています...",
                }))

                result = await engine.start_game(hero_name)
                await websocket.send_text(json.dumps({
                    "type": "turn_result",
                    **result.model_dump(),
                }))

            elif msg.type == "action":
                if engine is None:
                    await websocket.send_text(json.dumps({
                        "type": "error",
                        "content": "ゲームが開始されていません。",
                    }))
                    continue

                await websocket.send_text(json.dumps({
                    "type": "loading",
                    "agent": "system",
                    "content": "考え中...",
                }))

                result = await engine.process_action(msg.content)
                await websocket.send_text(json.dumps({
                    "type": "turn_result",
                    **result.model_dump(),
                }))

            elif msg.type == "chat":
                # Lina free-talk mode (RAG)
                if session_id not in chat_sessions:
                    chat_sessions[session_id] = LinaChatSession()

                await websocket.send_text(json.dumps({
                    "type": "loading",
                    "agent": "ally",
                    "content": "リーナが考えています...",
                }))

                try:
                    reply = await chat_sessions[session_id].chat(msg.content)
                except Exception as e:
                    logger.error("Lina chat error: %s", e)
                    reply = "...ごめん、ちょっとうまく言葉が出てこない。もう一度聞いてくれる？"

                await websocket.send_text(json.dumps({
                    "type": "chat_response",
                    "agent": "ally",
                    "agent_label": "リーナ",
                    "content": reply,
                }))

            else:
                await websocket.send_text(json.dumps({
                    "type": "error",
                    "content": f"不明なメッセージタイプ: {msg.type}",
                }))

    except WebSocketDisconnect:
        logger.info("WebSocket disconnected: %s", session_id)
    except Exception as e:
        logger.exception("WebSocket error for session %s", session_id)
        try:
            await websocket.send_text(json.dumps({
                "type": "error",
                "content": f"エラーが発生しました: {str(e)}",
            }))
        except Exception:
            pass
    finally:
        sessions.pop(session_id, None)
        chat_sessions.pop(session_id, None)
