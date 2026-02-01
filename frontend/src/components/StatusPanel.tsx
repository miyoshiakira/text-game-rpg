import type { GameState } from "../types/game";

interface StatusPanelProps {
  gameState: GameState | null;
}

function HpBar({ current, max, color }: { current: number; max: number; color: string }) {
  const pct = max > 0 ? (current / max) * 100 : 0;
  return (
    <div className="hp-bar-container">
      <div
        className="hp-bar-fill"
        style={{ width: `${pct}%`, backgroundColor: color }}
      />
      <span className="hp-bar-text">
        {current}/{max}
      </span>
    </div>
  );
}

export function StatusPanel({ gameState }: StatusPanelProps) {
  if (!gameState) {
    return (
      <div className="status-panel">
        <div className="status-section">
          <h3>AI RPG Adventure</h3>
          <p className="status-hint">
            名前を入力して冒険を始めよう
          </p>
          <div className="status-commands">
            <h4>特殊コマンド</h4>
            <ul>
              <li><code>作戦会議</code> - AutoGen作戦会議</li>
              <li><code>クエスト探す</code> - CrewAIクエスト生成</li>
            </ul>
          </div>
        </div>
      </div>
    );
  }

  const { hero, ally, enemy, location, phase, turn } = gameState;

  const phaseLabel: Record<string, string> = {
    exploration: "探索中",
    combat: "戦闘中",
    dialogue: "会話中",
    event: "イベント",
  };

  return (
    <div className="status-panel">
      {/* Location */}
      <div className="status-section status-location">
        <div className="location-name">{location}</div>
        <div className="phase-badge" data-phase={phase}>
          {phaseLabel[phase] ?? phase}
        </div>
        <div className="turn-count">Turn {turn}</div>
      </div>

      {/* Hero */}
      <div className="status-section">
        <h3>{hero.name}</h3>
        <div className="stat-row">
          <span>HP</span>
          <HpBar current={hero.hp} max={hero.max_hp} color="#e74c3c" />
        </div>
        <div className="stat-row">
          <span>MP</span>
          <HpBar current={hero.mp} max={hero.max_mp} color="#3498db" />
        </div>
        <div className="stat-grid">
          <div>LV {hero.level}</div>
          <div>EXP {hero.exp}</div>
          <div>ATK {hero.attack}</div>
          <div>DEF {hero.defense}</div>
        </div>
      </div>

      {/* Ally */}
      <div className="status-section">
        <h3 className="ally-name">{ally.name}</h3>
        <div className="stat-row">
          <span>HP</span>
          <HpBar current={ally.hp} max={ally.max_hp} color="#27ae60" />
        </div>
        <div className="stat-row">
          <span>MP</span>
          <HpBar current={ally.mp} max={ally.max_mp} color="#3498db" />
        </div>
      </div>

      {/* Enemy */}
      {enemy && (
        <div className="status-section status-enemy">
          <h3 className="enemy-name">{enemy.name}</h3>
          <div className="stat-row">
            <span>HP</span>
            <HpBar current={enemy.hp} max={enemy.max_hp} color="#c0392b" />
          </div>
          <div className="stat-grid">
            <div>ATK {enemy.attack}</div>
            <div>DEF {enemy.defense}</div>
          </div>
        </div>
      )}

      {/* Commands hint */}
      <div className="status-section status-commands">
        <h4>特殊コマンド</h4>
        <ul>
          <li><code>作戦会議</code> - AutoGen</li>
          <li><code>クエスト探す</code> - CrewAI</li>
        </ul>
      </div>
    </div>
  );
}
