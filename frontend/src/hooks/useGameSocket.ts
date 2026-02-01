import { useCallback, useEffect, useRef, useState } from "react";
import type { AgentMessage, GameState, WSResponse } from "../types/game";

const WS_URL =
  import.meta.env.VITE_WS_URL ?? `ws://${window.location.hostname}:8000/ws/game`;

export function useGameSocket() {
  const ws = useRef<WebSocket | null>(null);
  const [connected, setConnected] = useState(false);
  const [gameStarted, setGameStarted] = useState(false);
  const [loading, setLoading] = useState(false);
  const [messages, setMessages] = useState<AgentMessage[]>([]);
  const [chatMessages, setChatMessages] = useState<AgentMessage[]>([]);
  const [gameState, setGameState] = useState<GameState | null>(null);

  useEffect(() => {
    const socket = new WebSocket(WS_URL);
    ws.current = socket;

    socket.onopen = () => setConnected(true);

    socket.onclose = () => {
      setConnected(false);
      setGameStarted(false);
    };

    socket.onmessage = (event) => {
      const data: WSResponse = JSON.parse(event.data);

      switch (data.type) {
        case "loading":
          setLoading(true);
          break;

        case "turn_result":
          setLoading(false);
          setGameStarted(true);
          setMessages((prev) => [...prev, ...data.messages]);
          setGameState(data.state);
          break;

        case "chat_response":
          setLoading(false);
          setChatMessages((prev) => [
            ...prev,
            {
              agent: data.agent,
              content: data.content,
              agent_label: data.agent_label,
            },
          ]);
          break;

        case "error":
          setLoading(false);
          setMessages((prev) => [
            ...prev,
            { agent: "system", content: data.content, agent_label: "System" },
          ]);
          setChatMessages((prev) => [
            ...prev,
            { agent: "system", content: data.content, agent_label: "System" },
          ]);
          break;
      }
    };

    socket.onerror = () => {
      setConnected(false);
    };

    return () => {
      socket.close();
    };
  }, []);

  const startGame = useCallback(
    (heroName: string) => {
      if (ws.current?.readyState === WebSocket.OPEN) {
        setMessages([]);
        setLoading(true);
        ws.current.send(
          JSON.stringify({ type: "start_game", hero_name: heroName })
        );
      }
    },
    []
  );

  const sendAction = useCallback(
    (content: string) => {
      if (ws.current?.readyState === WebSocket.OPEN) {
        setLoading(true);
        setMessages((prev) => [
          ...prev,
          { agent: "hero", content, agent_label: gameState?.hero.name ?? "You" },
        ]);
        ws.current.send(JSON.stringify({ type: "action", content }));
      }
    },
    [gameState]
  );

  const sendChat = useCallback(
    (content: string) => {
      if (ws.current?.readyState === WebSocket.OPEN) {
        setLoading(true);
        setChatMessages((prev) => [
          ...prev,
          { agent: "hero", content, agent_label: "あなた" },
        ]);
        ws.current.send(JSON.stringify({ type: "chat", content }));
      }
    },
    []
  );

  return {
    connected,
    gameStarted,
    loading,
    messages,
    chatMessages,
    gameState,
    startGame,
    sendAction,
    sendChat,
  };
}
