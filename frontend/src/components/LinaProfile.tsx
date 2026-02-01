export function LinaProfile() {
  return (
    <div className="status-panel lina-profile">
      <div className="status-section" style={{ textAlign: "center" }}>
        <div className="lina-avatar">
          <span style={{ fontSize: "3rem" }}>&#x1F3F9;</span>
        </div>
        <h3 className="ally-name" style={{ fontSize: "1.2rem", marginTop: 8 }}>
          リーナ・シルヴァノール
        </h3>
        <p style={{ color: "var(--text-secondary)", fontSize: "0.85rem" }}>
          エルフの弓使い
        </p>
      </div>

      <div className="status-section">
        <h4>プロフィール</h4>
        <ul className="lina-info-list">
          <li><span>年齢</span><span>102歳（人間換算: 20代前半）</span></li>
          <li><span>身長</span><span>165cm</span></li>
          <li><span>出身</span><span>翠緑郷（すいりょくきょう）</span></li>
          <li><span>武器</span><span>エルフの弓「風矢流」</span></li>
          <li><span>魔法</span><span>癒しの雫（回復魔法）</span></li>
        </ul>
      </div>

      <div className="status-section">
        <h4>性格</h4>
        <p style={{ fontSize: "0.8rem", color: "var(--text-secondary)", lineHeight: 1.7 }}>
          冷静沈着で知的。仲間思いで正直すぎるところがある。
          読書と薬草茶が好き。甘いものに目がない秘密を持つ。
        </p>
      </div>

      <div className="status-section">
        <h4 style={{ color: "var(--accent-blue)" }}>RAG Chat Mode</h4>
        <p style={{ fontSize: "0.75rem", color: "var(--text-muted)", lineHeight: 1.6 }}>
          リーナの設定資料をベクトルDBに格納し、
          質問内容に関連する情報を検索して応答に反映しています。
        </p>
      </div>
    </div>
  );
}
