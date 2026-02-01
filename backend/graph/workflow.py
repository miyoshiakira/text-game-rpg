"""
LangGraph workflow for the RPG game loop.

Flow:
  process_input -> game_master_action -> route_phase
    -> (combat) -> enemy_action -> ally_action -> resolve_turn -> END
    -> (other)  -> ally_action -> resolve_turn -> END
"""

from __future__ import annotations

import logging
import re

from langgraph.graph import StateGraph, END

from graph.state import GameGraphState, EnemyState
from agents.game_master import GameMasterAgent
from agents.enemy import EnemyAgent
from agents.ally import AllyAgent

logger = logging.getLogger(__name__)

gm_agent = GameMasterAgent()
enemy_agent = EnemyAgent()
ally_agent = AllyAgent()


def _parse_tags(text: str) -> dict:
    """Parse control tags from agent responses."""
    tags = {}

    phase_match = re.search(r"\[PHASE:(\w+)\]", text)
    if phase_match:
        tags["phase"] = phase_match.group(1)

    enemy_match = re.search(
        r"\[ENEMY:([^,]+),(\d+),(\d+),(\d+)\]", text
    )
    if enemy_match:
        tags["new_enemy"] = {
            "name": enemy_match.group(1),
            "hp": int(enemy_match.group(2)),
            "attack": int(enemy_match.group(3)),
            "defense": int(enemy_match.group(4)),
        }

    dmg_hero = re.search(r"\[DAMAGE_TO_HERO:(\d+)\]", text)
    if dmg_hero:
        tags["damage_to_hero"] = int(dmg_hero.group(1))

    dmg_enemy = re.search(r"\[DAMAGE_TO_ENEMY:(\d+)\]", text)
    if dmg_enemy:
        tags["damage_to_enemy"] = int(dmg_enemy.group(1))

    heal_hero = re.search(r"\[HEAL_HERO:(\d+)\]", text)
    if heal_hero:
        tags["heal_hero"] = int(heal_hero.group(1))

    if "[ENEMY_DEFEATED]" in text:
        tags["enemy_defeated"] = True

    exp_match = re.search(r"\[EXP:(\d+)\]", text)
    if exp_match:
        tags["exp"] = int(exp_match.group(1))

    # Parse ally-specific tags
    heal_match = re.search(r"\[HEAL:(\d+)\]", text)
    if heal_match:
        tags["heal_hero"] = int(heal_match.group(1))

    ally_dmg = re.search(r"\[DAMAGE_TO_ENEMY:(\d+)\]", text)
    if ally_dmg:
        tags["damage_to_enemy"] = int(ally_dmg.group(1))

    # Parse enemy damage tag
    enemy_dmg = re.search(r"\[DAMAGE:(\d+)\]", text)
    if enemy_dmg:
        tags["damage_to_hero"] = int(enemy_dmg.group(1))

    return tags


def _strip_tags(text: str) -> str:
    """Remove control tags from text for display."""
    cleaned = re.sub(r"\[(?:PHASE|ENEMY|DAMAGE[^]]*|HEAL[^]]*|EXP|ACTION|ENEMY_DEFEATED)[^\]]*\]", "", text)
    return cleaned.strip()


async def game_master_node(state: GameGraphState) -> dict:
    """Game Master interprets user input and narrates."""
    hero = state["hero"]
    ally = state["ally"]
    enemy = state["enemy"]

    response = await gm_agent.process_turn(
        user_input=state["user_input"],
        hero_name=hero["name"],
        hero_hp=hero["hp"],
        hero_max_hp=hero["max_hp"],
        ally_name=ally["name"],
        ally_hp=ally["hp"],
        enemy_name=enemy["name"] if enemy else None,
        enemy_hp=enemy["hp"] if enemy else None,
        location=state["location"],
        phase=state["phase"],
        history=state["history"],
    )

    tags = _parse_tags(response)
    display_text = _strip_tags(response)

    updates: dict = {
        "gm_response": response,
        "turn_messages": [{"agent": "game_master", "content": display_text, "agent_label": "ゲームマスター"}],
    }

    if "phase" in tags:
        updates["phase"] = tags["phase"]

    if "new_enemy" in tags:
        e = tags["new_enemy"]
        updates["enemy"] = EnemyState(
            name=e["name"],
            hp=e["hp"],
            max_hp=e["hp"],
            attack=e["attack"],
            defense=e["defense"],
            description="",
        )

    # Apply damage / heal from GM narration
    new_hero = dict(hero)
    if "damage_to_hero" in tags:
        new_hero["hp"] = max(0, new_hero["hp"] - tags["damage_to_hero"])

    if "heal_hero" in tags:
        new_hero["hp"] = min(new_hero["max_hp"], new_hero["hp"] + tags["heal_hero"])

    if "exp" in tags:
        new_hero["exp"] = new_hero["exp"] + tags["exp"]
        # Level up check
        if new_hero["exp"] >= new_hero["level"] * 100:
            new_hero["level"] += 1
            new_hero["max_hp"] += 10
            new_hero["hp"] = new_hero["max_hp"]
            new_hero["attack"] += 2
            new_hero["defense"] += 1

    updates["hero"] = new_hero

    # Apply damage to enemy
    if "damage_to_enemy" in tags and state.get("enemy"):
        new_enemy = dict(state["enemy"])
        new_enemy["hp"] = max(0, new_enemy["hp"] - tags["damage_to_enemy"])
        if new_enemy["hp"] <= 0 or tags.get("enemy_defeated"):
            updates["enemy"] = None
            updates["phase"] = "exploration"
        else:
            updates["enemy"] = new_enemy

    return updates


async def enemy_action_node(state: GameGraphState) -> dict:
    """Enemy takes an action during combat."""
    enemy = state["enemy"]
    if not enemy or enemy["hp"] <= 0:
        return {"enemy_response": ""}

    hero = state["hero"]
    ally = state["ally"]

    response = await enemy_agent.take_action(
        enemy_name=enemy["name"],
        enemy_hp=enemy["hp"],
        enemy_max_hp=enemy["max_hp"],
        hero_name=hero["name"],
        hero_hp=hero["hp"],
        ally_name=ally["name"],
        phase=state["phase"],
        history=state["history"],
    )

    tags = _parse_tags(response)
    display_text = _strip_tags(response)

    updates: dict = {
        "enemy_response": response,
        "turn_messages": state["turn_messages"] + [
            {"agent": "enemy", "content": display_text, "agent_label": enemy["name"]}
        ],
    }

    # Apply enemy damage to hero
    if "damage_to_hero" in tags:
        new_hero = dict(state["hero"])
        damage = max(1, tags["damage_to_hero"] - new_hero["defense"] // 2)
        new_hero["hp"] = max(0, new_hero["hp"] - damage)
        updates["hero"] = new_hero

        if new_hero["hp"] <= 0:
            updates["game_over"] = True

    return updates


async def ally_action_node(state: GameGraphState) -> dict:
    """Ally takes an action."""
    hero = state["hero"]
    enemy = state["enemy"]

    response = await ally_agent.take_action(
        hero_name=hero["name"],
        hero_hp=hero["hp"],
        hero_max_hp=hero["max_hp"],
        enemy_name=enemy["name"] if enemy else None,
        enemy_hp=enemy["hp"] if enemy else None,
        phase=state["phase"],
        location=state["location"],
        history=state["history"],
    )

    tags = _parse_tags(response)
    display_text = _strip_tags(response)

    updates: dict = {
        "ally_response": response,
        "turn_messages": state["turn_messages"] + [
            {"agent": "ally", "content": display_text, "agent_label": state["ally"]["name"]}
        ],
    }

    # Apply ally healing
    if "heal_hero" in tags:
        new_hero = dict(hero)
        new_hero["hp"] = min(new_hero["max_hp"], new_hero["hp"] + tags["heal_hero"])
        updates["hero"] = new_hero

    # Apply ally damage to enemy
    if "damage_to_enemy" in tags and enemy:
        new_enemy = dict(enemy)
        new_enemy["hp"] = max(0, new_enemy["hp"] - tags["damage_to_enemy"])
        if new_enemy["hp"] <= 0:
            updates["enemy"] = None
            updates["phase"] = "exploration"
        else:
            updates["enemy"] = new_enemy

    return updates


async def resolve_turn_node(state: GameGraphState) -> dict:
    """Resolve the turn: update history and increment turn counter."""
    new_history = list(state["history"])
    new_history.append({"role": "user", "content": state["user_input"]})

    for msg in state["turn_messages"]:
        new_history.append({"role": "assistant", "content": f"[{msg['agent']}] {msg['content']}"})

    # Keep history manageable
    if len(new_history) > 30:
        new_history = new_history[-20:]

    return {
        "history": new_history,
        "turn": state["turn"] + 1,
    }


def route_after_gm(state: GameGraphState) -> str:
    """Route based on game phase after GM action."""
    if state.get("game_over"):
        return "resolve_turn"
    if state["phase"] == "combat" and state.get("enemy"):
        return "enemy_action"
    return "ally_action"


def build_game_graph() -> StateGraph:
    """Build and compile the LangGraph game workflow."""
    graph = StateGraph(GameGraphState)

    graph.add_node("game_master", game_master_node)
    graph.add_node("enemy_action", enemy_action_node)
    graph.add_node("ally_action", ally_action_node)
    graph.add_node("resolve_turn", resolve_turn_node)

    graph.set_entry_point("game_master")

    graph.add_conditional_edges(
        "game_master",
        route_after_gm,
        {
            "enemy_action": "enemy_action",
            "ally_action": "ally_action",
            "resolve_turn": "resolve_turn",
        },
    )

    graph.add_edge("enemy_action", "ally_action")
    graph.add_edge("ally_action", "resolve_turn")
    graph.add_edge("resolve_turn", END)

    return graph.compile()


# Singleton compiled graph
game_workflow = build_game_graph()
