from __future__ import annotations

from pydantic import BaseModel


class CharacterStats(BaseModel):
    name: str
    hp: int
    max_hp: int
    mp: int
    max_mp: int
    attack: int
    defense: int
    level: int = 1
    exp: int = 0


class EnemyStats(BaseModel):
    name: str
    hp: int
    max_hp: int
    attack: int
    defense: int
    description: str = ""


class GameStateResponse(BaseModel):
    hero: CharacterStats
    ally: CharacterStats
    enemy: EnemyStats | None = None
    location: str
    phase: str
    turn: int


class AgentMessage(BaseModel):
    agent: str  # "game_master", "enemy", "ally", "system"
    content: str
    agent_label: str = ""


class TurnResult(BaseModel):
    messages: list[AgentMessage]
    state: GameStateResponse


class StartGameRequest(BaseModel):
    hero_name: str


class ActionRequest(BaseModel):
    content: str


# WebSocket message types
class WSMessage(BaseModel):
    type: str  # "start_game", "action"
    content: str = ""
    hero_name: str = ""
