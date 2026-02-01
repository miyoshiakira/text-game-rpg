from __future__ import annotations

from typing import TypedDict


class HeroState(TypedDict):
    name: str
    hp: int
    max_hp: int
    mp: int
    max_mp: int
    attack: int
    defense: int
    level: int
    exp: int


class AllyState(TypedDict):
    name: str
    hp: int
    max_hp: int
    mp: int
    max_mp: int
    attack: int
    defense: int


class EnemyState(TypedDict):
    name: str
    hp: int
    max_hp: int
    attack: int
    defense: int
    description: str


class GameGraphState(TypedDict):
    hero: HeroState
    ally: AllyState
    enemy: EnemyState | None
    location: str
    phase: str  # exploration, combat, dialogue, event
    user_input: str
    turn: int
    history: list[dict]  # conversation history
    turn_messages: list[dict]  # messages from current turn
    game_over: bool
    gm_response: str
    enemy_response: str
    ally_response: str


def create_initial_state(hero_name: str) -> GameGraphState:
    return GameGraphState(
        hero=HeroState(
            name=hero_name,
            hp=100,
            max_hp=100,
            mp=50,
            max_mp=50,
            attack=12,
            defense=8,
            level=1,
            exp=0,
        ),
        ally=AllyState(
            name="リーナ",
            hp=80,
            max_hp=80,
            mp=40,
            max_mp=40,
            attack=10,
            defense=6,
        ),
        enemy=None,
        location="暗い森の入口",
        phase="exploration",
        user_input="",
        turn=0,
        history=[],
        turn_messages=[],
        game_over=False,
        gm_response="",
        enemy_response="",
        ally_response="",
    )
