export interface CharacterStats {
  name: string;
  hp: number;
  max_hp: number;
  mp: number;
  max_mp: number;
  attack: number;
  defense: number;
  level: number;
  exp: number;
}

export interface EnemyStats {
  name: string;
  hp: number;
  max_hp: number;
  attack: number;
  defense: number;
  description: string;
}

export interface GameState {
  hero: CharacterStats;
  ally: CharacterStats;
  enemy: EnemyStats | null;
  location: string;
  phase: string;
  turn: number;
}

export interface AgentMessage {
  agent: string;
  content: string;
  agent_label: string;
}

export interface TurnResult {
  type: "turn_result";
  messages: AgentMessage[];
  state: GameState;
}

export interface LoadingMessage {
  type: "loading";
  agent: string;
  content: string;
}

export interface ErrorMessage {
  type: "error";
  content: string;
}

export interface ChatResponse {
  type: "chat_response";
  agent: string;
  agent_label: string;
  content: string;
}

export type AppMode = "game" | "chat";

export type WSResponse = TurnResult | LoadingMessage | ErrorMessage | ChatResponse;
