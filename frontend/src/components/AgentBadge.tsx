interface AgentBadgeProps {
  agent: string;
  label: string;
}

const AGENT_COLORS: Record<string, string> = {
  game_master: "#c9a227",
  enemy: "#c0392b",
  ally: "#27ae60",
  hero: "#3498db",
  system: "#7f8c8d",
};

export function AgentBadge({ agent, label }: AgentBadgeProps) {
  const color = AGENT_COLORS[agent] ?? "#95a5a6";

  return (
    <span
      className="agent-badge"
      style={{
        backgroundColor: color,
        color: "#fff",
        padding: "2px 8px",
        borderRadius: "4px",
        fontSize: "0.75rem",
        fontWeight: 700,
        marginRight: "8px",
        display: "inline-block",
        minWidth: "60px",
        textAlign: "center",
      }}
    >
      {label}
    </span>
  );
}
