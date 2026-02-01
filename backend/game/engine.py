"""
Game engine: manages sessions and orchestrates LangGraph workflow.
"""

from __future__ import annotations

import logging

from graph.state import GameGraphState, create_initial_state
from graph.workflow import game_workflow
from agents.game_master import GameMasterAgent
from agents.ally import AllyAgent
from agents.crew import generate_quest
from agents.autogen_chat import run_war_council
from game.models import (
    TurnResult,
    AgentMessage,
    GameStateResponse,
    CharacterStats,
    EnemyStats,
)

logger = logging.getLogger(__name__)


class GameEngine:
    """Manages a single game session."""

    def __init__(self, session_id: str):
        self.session_id = session_id
        self.state: GameGraphState | None = None
        self._gm = GameMasterAgent()
        self._ally = AllyAgent()

    def _build_state_response(self) -> GameStateResponse:
        s = self.state
        hero = s["hero"]
        ally = s["ally"]
        enemy = s["enemy"]

        return GameStateResponse(
            hero=CharacterStats(
                name=hero["name"],
                hp=hero["hp"],
                max_hp=hero["max_hp"],
                mp=hero["mp"],
                max_mp=hero["max_mp"],
                attack=hero["attack"],
                defense=hero["defense"],
                level=hero["level"],
                exp=hero["exp"],
            ),
            ally=CharacterStats(
                name=ally["name"],
                hp=ally["hp"],
                max_hp=ally["max_hp"],
                mp=ally["mp"],
                max_mp=ally["max_mp"],
                attack=ally["attack"],
                defense=ally["defense"],
            ),
            enemy=EnemyStats(
                name=enemy["name"],
                hp=enemy["hp"],
                max_hp=enemy["max_hp"],
                attack=enemy["attack"],
                defense=enemy["defense"],
                description=enemy.get("description", ""),
            ) if enemy else None,
            location=s["location"],
            phase=s["phase"],
            turn=s["turn"],
        )

    async def start_game(self, hero_name: str) -> TurnResult:
        """Initialize and start a new game."""
        self.state = create_initial_state(hero_name)

        messages: list[AgentMessage] = []

        # GM opening narration
        try:
            gm_text = await self._gm.narrate_opening(
                hero_name, self.state["ally"]["name"]
            )
            # Strip tags for display
            import re
            display = re.sub(r"\[[^\]]*\]", "", gm_text).strip()
            messages.append(AgentMessage(
                agent="game_master",
                content=display,
                agent_label="ゲームマスター",
            ))
        except Exception as e:
            logger.error("GM opening failed: %s", e)
            messages.append(AgentMessage(
                agent="game_master",
                content=(
                    f"あなた――{hero_name}は、暗い森の入口で目を覚ました。"
                    "記憶がない。傍らにはエルフの弓使いリーナが心配そうにこちらを見ている。"
                    "遠くから不気味な唸り声が聞こえる..."
                ),
                agent_label="ゲームマスター",
            ))

        # Ally greeting
        try:
            ally_text = await self._ally.react_to_opening(hero_name)
            import re
            display = re.sub(r"\[[^\]]*\]", "", ally_text).strip()
            messages.append(AgentMessage(
                agent="ally",
                content=display,
                agent_label="リーナ",
            ))
        except Exception as e:
            logger.error("Ally opening failed: %s", e)
            messages.append(AgentMessage(
                agent="ally",
                content=(
                    f"「{hero_name}、やっと目が覚めたのね！"
                    "ここは魔王の領域に近い森よ。気をつけて。」"
                ),
                agent_label="リーナ",
            ))

        # Store in history
        for msg in messages:
            self.state["history"].append({
                "role": "assistant",
                "content": f"[{msg.agent}] {msg.content}",
            })

        return TurnResult(
            messages=messages,
            state=self._build_state_response(),
        )

    async def process_action(self, user_input: str) -> TurnResult:
        """Process a player action through the LangGraph workflow."""
        if self.state is None:
            raise RuntimeError("Game not started")

        # Check for special commands
        lower_input = user_input.strip().lower()

        if lower_input in ("作戦会議", "war council", "会議"):
            return await self._run_war_council()

        if lower_input in ("クエスト探す", "quest", "クエスト"):
            return await self._generate_quest()

        # Set user input and clear turn messages
        self.state["user_input"] = user_input
        self.state["turn_messages"] = []

        # Run LangGraph workflow
        try:
            result_state = await game_workflow.ainvoke(dict(self.state))
            self.state.update(result_state)
        except Exception as e:
            logger.error("Workflow error: %s", e)
            return TurnResult(
                messages=[AgentMessage(
                    agent="system",
                    content=f"エラーが発生しました。もう一度お試しください。({e})",
                    agent_label="システム",
                )],
                state=self._build_state_response(),
            )

        # Build response messages
        messages = []
        for msg in self.state.get("turn_messages", []):
            messages.append(AgentMessage(
                agent=msg["agent"],
                content=msg["content"],
                agent_label=msg.get("agent_label", msg["agent"]),
            ))

        # Check game over
        if self.state.get("game_over"):
            messages.append(AgentMessage(
                agent="system",
                content="あなたは倒れた...。冒険はここで終わりを告げる。【GAME OVER】",
                agent_label="システム",
            ))

        return TurnResult(
            messages=messages,
            state=self._build_state_response(),
        )

    async def _run_war_council(self) -> TurnResult:
        """Run an AutoGen war council discussion."""
        situation = (
            f"場所: {self.state['location']}, "
            f"フェーズ: {self.state['phase']}"
        )
        if self.state["enemy"]:
            situation += f", 敵: {self.state['enemy']['name']}"

        council_messages = await run_war_council(
            hero_name=self.state["hero"]["name"],
            ally_name=self.state["ally"]["name"],
            situation=situation,
        )

        messages = [
            AgentMessage(
                agent="system",
                content="=== 作戦会議が始まった ===",
                agent_label="システム",
            )
        ]

        for msg in council_messages:
            agent_name = msg["agent"]
            label = agent_name
            if agent_name == "GameMaster":
                label = "ゲームマスター"
            elif agent_name == self.state["ally"]["name"].replace(" ", "_"):
                label = self.state["ally"]["name"]
            messages.append(AgentMessage(
                agent=agent_name.lower(),
                content=msg["content"],
                agent_label=label,
            ))

        messages.append(AgentMessage(
            agent="system",
            content="=== 作戦会議が終了した ===",
            agent_label="システム",
        ))

        return TurnResult(
            messages=messages,
            state=self._build_state_response(),
        )

    async def _generate_quest(self) -> TurnResult:
        """Generate a quest using CrewAI."""
        context = (
            f"プレイヤー: {self.state['hero']['name']} "
            f"(レベル{self.state['hero']['level']}), "
            f"場所: {self.state['location']}, "
            f"フェーズ: {self.state['phase']}"
        )

        quest_text = await generate_quest(context)

        messages = [
            AgentMessage(
                agent="system",
                content="=== 新しいクエスト情報 ===",
                agent_label="システム",
            ),
            AgentMessage(
                agent="game_master",
                content=quest_text,
                agent_label="ゲームマスター",
            ),
        ]

        return TurnResult(
            messages=messages,
            state=self._build_state_response(),
        )
