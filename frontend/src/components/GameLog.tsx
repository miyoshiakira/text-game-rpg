import { useEffect, useRef } from "react";
import type { AgentMessage } from "../types/game";
import { AgentBadge } from "./AgentBadge";

interface GameLogProps {
  messages: AgentMessage[];
  loading: boolean;
}

export function GameLog({ messages, loading }: GameLogProps) {
  const bottomRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, loading]);

  return (
    <div className="game-log">
      {messages.length === 0 && !loading && (
        <div className="log-empty">
          冒険者の名前を入力してゲームを開始しよう
        </div>
      )}

      {messages.map((msg, i) => (
        <div key={i} className={`log-entry log-entry--${msg.agent}`}>
          <AgentBadge agent={msg.agent} label={msg.agent_label || msg.agent} />
          <span className="log-content">{msg.content}</span>
        </div>
      ))}

      {loading && (
        <div className="log-entry log-entry--loading">
          <span className="loading-dots">
            <span>.</span><span>.</span><span>.</span>
          </span>
        </div>
      )}

      <div ref={bottomRef} />
    </div>
  );
}
