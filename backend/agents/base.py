from langchain_ollama import ChatOllama
from langchain_core.messages import SystemMessage, HumanMessage

import config


def get_llm(temperature: float = 0.8) -> ChatOllama:
    return ChatOllama(
        model=config.MODEL_NAME,
        base_url=config.OLLAMA_BASE_URL,
        temperature=temperature,
    )


class BaseAgent:
    """Base class for all RPG agents."""

    def __init__(self, system_prompt: str, temperature: float = 0.8):
        self.llm = get_llm(temperature)
        self.system_prompt = system_prompt

    async def invoke(self, user_message: str) -> str:
        messages = [
            SystemMessage(content=self.system_prompt),
            HumanMessage(content=user_message),
        ]
        response = await self.llm.ainvoke(messages)
        return response.content

    async def invoke_with_history(
        self, history: list[dict], user_message: str
    ) -> str:
        messages = [SystemMessage(content=self.system_prompt)]
        for msg in history[-10:]:  # Keep last 10 messages for context
            if msg["role"] == "user":
                messages.append(HumanMessage(content=msg["content"]))
            else:
                from langchain_core.messages import AIMessage
                messages.append(AIMessage(content=msg["content"]))
        messages.append(HumanMessage(content=user_message))
        response = await self.llm.ainvoke(messages)
        return response.content
