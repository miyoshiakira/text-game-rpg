import { useState } from "react";
import { useGameSocket } from "./hooks/useGameSocket";
import { GameLog } from "./components/GameLog";
import { PromptInput } from "./components/PromptInput";
import { StatusPanel } from "./components/StatusPanel";
import { LinaProfile } from "./components/LinaProfile";
import type { AppMode } from "./types/game";
import "./App.css";

function App() {
  const {
    connected,
    gameStarted,
    loading,
    messages,
    chatMessages,
    gameState,
    startGame,
    sendAction,
    sendChat,
  } = useGameSocket();

  const [mode, setMode] = useState<AppMode>("game");

  return (
    <div className="app">
      <header className="app-header">
        <h1>AI RPG Adventure</h1>

        <nav className="mode-tabs">
          <button
            className={`mode-tab ${mode === "game" ? "active" : ""}`}
            onClick={() => setMode("game")}
          >
            冒険モード
          </button>
          <button
            className={`mode-tab ${mode === "chat" ? "active" : ""}`}
            onClick={() => setMode("chat")}
          >
            リーナとトーク
          </button>
        </nav>

        <span className={`connection-status ${connected ? "online" : "offline"}`}>
          {connected ? "Connected" : "Disconnected"}
        </span>
      </header>

      <main className="app-main">
        <aside className="app-sidebar">
          {mode === "game" ? (
            <StatusPanel gameState={gameState} />
          ) : (
            <LinaProfile />
          )}
        </aside>

        <section className="app-game">
          {mode === "game" ? (
            <>
              <GameLog messages={messages} loading={loading} />
              <PromptInput
                mode="game"
                gameStarted={gameStarted}
                loading={loading}
                connected={connected}
                onStartGame={startGame}
                onSendAction={sendAction}
                onSendChat={sendChat}
              />
            </>
          ) : (
            <>
              <GameLog messages={chatMessages} loading={loading} />
              <PromptInput
                mode="chat"
                gameStarted={true}
                loading={loading}
                connected={connected}
                onStartGame={startGame}
                onSendAction={sendAction}
                onSendChat={sendChat}
              />
            </>
          )}
        </section>
      </main>
    </div>
  );
}

export default App;
