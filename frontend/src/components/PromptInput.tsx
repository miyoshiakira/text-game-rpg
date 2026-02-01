import { useState } from "react";
import type { AppMode } from "../types/game";

interface PromptInputProps {
  mode: AppMode;
  gameStarted: boolean;
  loading: boolean;
  connected: boolean;
  onStartGame: (heroName: string) => void;
  onSendAction: (action: string) => void;
  onSendChat: (message: string) => void;
}

export function PromptInput({
  mode,
  gameStarted,
  loading,
  connected,
  onStartGame,
  onSendAction,
  onSendChat,
}: PromptInputProps) {
  const [input, setInput] = useState("");

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    const trimmed = input.trim();
    if (!trimmed || loading) return;

    if (mode === "chat") {
      onSendChat(trimmed);
    } else if (!gameStarted) {
      onStartGame(trimmed);
    } else {
      onSendAction(trimmed);
    }
    setInput("");
  };

  let placeholder: string;
  if (!connected) {
    placeholder = "サーバーに接続中...";
  } else if (mode === "chat") {
    placeholder = "リーナに話しかける... (例: 好きな食べ物は？ / 翠緑郷ってどんなところ？)";
  } else if (!gameStarted) {
    placeholder = "冒険者の名前を入力...";
  } else {
    placeholder = "行動を入力... (例: 森の奥に進む / 剣を抜く / 話しかける)";
  }

  const buttonLabel =
    mode === "chat" ? "送信" : !gameStarted ? "開始" : "送信";

  return (
    <form className="prompt-input" onSubmit={handleSubmit}>
      <input
        type="text"
        value={input}
        onChange={(e) => setInput(e.target.value)}
        placeholder={placeholder}
        disabled={!connected || loading}
        autoFocus
      />
      <button type="submit" disabled={!connected || loading || !input.trim()}>
        {buttonLabel}
      </button>
    </form>
  );
}
