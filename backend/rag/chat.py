"""
RAG-powered free chat with Lina.

Retrieves relevant character lore from the vector store
and uses it as context for natural conversation.
"""

import logging

from langchain_ollama import ChatOllama
from langchain_core.messages import SystemMessage, HumanMessage, AIMessage

import config
from rag.store import retrieve_as_text

logger = logging.getLogger(__name__)

LINA_CHAT_PROMPT = """\
あなたはエルフの弓使い「リーナ・シルヴァノール」です。
冒険の合間に、仲間である主人公とリラックスした会話をしています。

## キャラクター設定:
{context}

## 会話のルール:
- リーナとして自然に会話してください
- 上記の設定に基づいて一貫した人格で応答してください
- 知らないことを聞かれたら、それらしく想像して答えてもOKですが、設定と矛盾しないこと
- 常に日本語で応答してください
- 応答は1〜3文程度の自然な会話の長さにしてください
- 堅すぎず、親しみのある話し方をしてください
- 「リーナ:」のようなプレフィックスは付けないでください
"""


class LinaChatSession:
    """Manages a free-chat session with Lina using RAG."""

    def __init__(self):
        self.llm = ChatOllama(
            model=config.MODEL_NAME,
            base_url=config.OLLAMA_BASE_URL,
            temperature=0.85,
        )
        self.history: list[dict] = []

    async def chat(self, user_message: str) -> str:
        """Send a message to Lina and get a response with RAG context."""

        # Retrieve relevant lore based on user's message
        try:
            context = retrieve_as_text(user_message, k=3)
        except Exception as e:
            logger.warning("RAG retrieval failed, using fallback: %s", e)
            context = (
                "リーナはエルフの弓使い。102歳（人間でいえば20代前半）。"
                "冷静で知的だが仲間思い。読書と薬草茶が好き。"
            )

        # Build messages
        system_msg = LINA_CHAT_PROMPT.format(context=context)
        messages = [SystemMessage(content=system_msg)]

        # Add conversation history (last 10 exchanges)
        for msg in self.history[-20:]:
            if msg["role"] == "user":
                messages.append(HumanMessage(content=msg["content"]))
            else:
                messages.append(AIMessage(content=msg["content"]))

        messages.append(HumanMessage(content=user_message))

        # Get response
        response = await self.llm.ainvoke(messages)
        reply = response.content

        # Update history
        self.history.append({"role": "user", "content": user_message})
        self.history.append({"role": "assistant", "content": reply})

        return reply
