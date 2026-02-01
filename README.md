# AI RPG Text Adventure

ローカルLLM（Gemma3）を活用したテキストベースのRPGゲーム。
複数のAIエージェントがそれぞれの役割を演じ、プレイヤーのプロンプト入力で物語が進行する。

## アーキテクチャ

| レイヤー | 技術 |
|---|---|
| Frontend | React + TypeScript (Vite) |
| Backend API | Python (FastAPI + WebSocket) |
| AI Orchestration | LangGraph / CrewAI / AutoGen |
| LLM | Ollama + Gemma3（ローカル実行） |
| Infrastructure | Docker Compose |

## AIエージェント構成

| エージェント | 役割 | フレームワーク |
|---|---|---|
| ゲームマスター | 物語進行・世界描写・ルール管理 | LangGraph |
| 敵エージェント | 敵の行動・台詞・戦術判断 | LangGraph |
| 仲間エージェント（リーナ） | 支援・回復・アドバイス | LangGraph |
| 主人公 | ユーザーのプロンプト入力で操作 | — |
| クエスト生成クルー | 複数エージェント協力でクエスト設計 | CrewAI |
| 作戦会議 | GM・味方・戦略家がグループチャットで議論 | AutoGen |

## 起動方法

### Docker（推奨）

```bash
docker compose up --build
```

初回起動時はGemma3モデルのダウンロードが自動実行される（数GB、回線速度に依存）。

### ローカル起動（Docker不使用）

```bash
# 1. Ollama起動 + モデル取得
ollama serve
ollama pull gemma3

# 2. Backend
cd backend
pip install -r requirements.txt
uvicorn main:app --reload

# 3. Frontend
cd frontend
npm install
npm run dev
```

## 接続先

| サービス | URL | 用途 |
|---|---|---|
| **Frontend UI** | http://localhost:5173 | ゲーム画面（ブラウザでアクセス） |
| Backend API | http://localhost:8000 | FastAPI（フロントが内部接続） |
| Ollama | http://localhost:11434 | LLM（バックエンドが内部接続） |

起動後、ブラウザで **http://localhost:5173** を開いてプレイ開始。

## 遊び方

1. ブラウザで http://localhost:5173 を開く
2. 冒険者の名前を入力して「開始」を押す
3. テキストで行動を入力して物語を進める（例: `森の奥に進む` / `剣を抜く` / `話しかける`）

### 特殊コマンド

| コマンド | 機能 | 使用フレームワーク |
|---|---|---|
| `作戦会議` | 複数エージェントによる戦略会議を発動 | AutoGen |
| `クエスト探す` | サイドクエストを自動生成 | CrewAI |

## プロジェクト構成

```
text-game-rpg/
├── docker-compose.yml
├── .env
├── backend/
│   ├── main.py                 # FastAPI + WebSocket
│   ├── config.py
│   ├── agents/
│   │   ├── base.py             # BaseAgent (LangChain + Ollama)
│   │   ├── game_master.py      # ゲームマスター
│   │   ├── enemy.py            # 敵エージェント
│   │   ├── ally.py             # 仲間エージェント
│   │   ├── crew.py             # CrewAI統合
│   │   └── autogen_chat.py     # AutoGen統合
│   ├── graph/
│   │   ├── state.py            # LangGraph状態定義
│   │   └── workflow.py         # LangGraphワークフロー
│   └── game/
│       ├── models.py           # Pydanticモデル
│       └── engine.py           # ゲームエンジン
└── frontend/
    └── src/
        ├── App.tsx
        ├── components/         # GameLog, PromptInput, StatusPanel
        ├── hooks/              # useGameSocket (WebSocket)
        └── types/              # TypeScript型定義
```
