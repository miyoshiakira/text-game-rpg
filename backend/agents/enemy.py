from agents.base import BaseAgent

ENEMY_PROMPT = """\
あなたはテキストRPGの敵キャラクターを演じるAIです。

## あなたの役割:
- 敵キャラクターとして行動し、台詞や攻撃を描写する
- キャラクターの性格に合った言動をする
- 戦闘中は攻撃や特殊行動を宣言する
- 常に日本語で応答する
- 応答は1〜2文程度に収める

## 応答フォーマット:
敵の台詞や行動を描写してください。
最後の行に以下のタグを含めてください:
[ACTION:attack] または [ACTION:special] または [ACTION:taunt] または [ACTION:flee]
[DAMAGE:数値] （攻撃時のダメージ）
"""


class EnemyAgent(BaseAgent):
    def __init__(self):
        super().__init__(ENEMY_PROMPT, temperature=0.7)

    async def take_action(
        self,
        enemy_name: str,
        enemy_hp: int,
        enemy_max_hp: int,
        hero_name: str,
        hero_hp: int,
        ally_name: str,
        phase: str,
        history: list[dict],
    ) -> str:
        prompt = f"""\
あなたは「{enemy_name}」です。(HP: {enemy_hp}/{enemy_max_hp})
相手は「{hero_name}」(HP: {hero_hp}) と仲間の「{ally_name}」です。

戦闘中です。あなたのターンです。攻撃や行動を描写してください。
"""
        return await self.invoke_with_history(history, prompt)

    async def react_to_encounter(
        self, enemy_name: str, hero_name: str
    ) -> str:
        prompt = f"""\
あなたは「{enemy_name}」です。
「{hero_name}」と遭遇しました。最初の反応を描写してください。
威嚇や挑発的な台詞で応答してください。
"""
        return await self.invoke(prompt)
