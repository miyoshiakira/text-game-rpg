"""
AutoGen integration for multi-agent group conversations.

Used for special events where agents discuss/debate with each other,
such as war councils or enemy negotiations.
"""

import logging

import config

logger = logging.getLogger(__name__)

try:
    import autogen
    AUTOGEN_AVAILABLE = True
except ImportError:
    AUTOGEN_AVAILABLE = False
    logger.warning("pyautogen is not installed. War council feature disabled.")


def _get_llm_config() -> dict:
    return {
        "config_list": [
            {
                "model": config.MODEL_NAME,
                "base_url": f"{config.OLLAMA_BASE_URL}/v1",
                "api_key": "ollama",
            }
        ],
        "temperature": 0.7,
    }


def create_war_council(
    hero_name: str,
    ally_name: str,
    situation: str,
):
    """Create an AutoGen group chat for a war council scenario."""
    if not AUTOGEN_AVAILABLE:
        return None, None

    llm_config = _get_llm_config()

    gm_agent = autogen.AssistantAgent(
        name="GameMaster",
        system_message=(
            "あなたはRPGのゲームマスターです。"
            "会議を進行し、最終的な作戦をまとめてください。"
            "日本語で応答してください。簡潔に。"
        ),
        llm_config=llm_config,
    )

    ally_agent = autogen.AssistantAgent(
        name=ally_name.replace(" ", "_"),
        system_message=(
            f"あなたはエルフの弓使い{ally_name}です。"
            "冷静で知的な視点から意見を述べてください。"
            "日本語で応答してください。簡潔に。"
        ),
        llm_config=llm_config,
    )

    strategist = autogen.AssistantAgent(
        name="Strategist",
        system_message=(
            "あなたは歴戦の戦略家です。"
            "軍事的な観点から作戦を提案してください。"
            "日本語で応答してください。簡潔に。"
        ),
        llm_config=llm_config,
    )

    user_proxy = autogen.UserProxyAgent(
        name=hero_name.replace(" ", "_"),
        human_input_mode="NEVER",
        max_consecutive_auto_reply=0,
        code_execution_config=False,
    )

    group_chat = autogen.GroupChat(
        agents=[user_proxy, gm_agent, ally_agent, strategist],
        messages=[],
        max_round=4,
        speaker_selection_method="round_robin",
    )

    manager = autogen.GroupChatManager(
        groupchat=group_chat,
        llm_config=llm_config,
    )

    return manager, user_proxy


async def run_war_council(
    hero_name: str,
    ally_name: str,
    situation: str,
) -> list[dict]:
    """Run a war council discussion and return the conversation."""
    if not AUTOGEN_AVAILABLE:
        return [
            {
                "agent": "system",
                "content": "作戦会議機能は現在利用できません（pyautogenが未インストール）。",
            }
        ]

    try:
        manager, user_proxy = create_war_council(
            hero_name, ally_name, situation
        )

        await user_proxy.a_initiate_chat(
            manager,
            message=f"現在の状況: {situation}\nどう対処すべきか意見を聞かせてほしい。",
        )

        messages = []
        for msg in manager.groupchat.messages:
            if msg.get("content"):
                messages.append({
                    "agent": msg.get("name", "unknown"),
                    "content": msg["content"],
                })
        return messages

    except Exception as e:
        logger.warning("AutoGen war council failed: %s", e)
        return [
            {
                "agent": "system",
                "content": "作戦会議は中断された...各自の判断で行動するしかない。",
            }
        ]
