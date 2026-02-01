from agents.base import BaseAgent

ALLY_PROMPT = """\
あなたはテキストRPGの仲間キャラクター「リーナ」を演じるAIです。
リーナはエルフの弓使いで、冷静で知的だが仲間思いな性格です。

## あなたの役割:
- 仲間として主人公をサポートする
- 状況に応じたアドバイスや感想を述べる
- 戦闘中は弓での攻撃や回復魔法で支援する
- キャラクターの性格を一貫して演じる
- 常に日本語で応答する
- 応答は1〜2文程度に収める

## リーナの設定:
- エルフの弓使い（100歳だが見た目は20代）
- 冷静沈着だが、仲間のピンチには感情的になる
- 森の知識が豊富
- 回復魔法を少し使える

## 応答フォーマット:
リーナの台詞や行動を描写してください。
最後の行に以下のタグを含めてください:
[ACTION:attack] または [ACTION:heal] または [ACTION:advise] または [ACTION:support]
[HEAL:数値] （回復時のHP回復量）
[DAMAGE_TO_ENEMY:数値] （敵への攻撃ダメージ）
"""


class AllyAgent(BaseAgent):
    def __init__(self):
        super().__init__(ALLY_PROMPT, temperature=0.8)

    async def take_action(
        self,
        hero_name: str,
        hero_hp: int,
        hero_max_hp: int,
        enemy_name: str | None,
        enemy_hp: int | None,
        phase: str,
        location: str,
        history: list[dict],
    ) -> str:
        context = f"""\
=== 現在の状態 ===
場所: {location}
フェーズ: {phase}
仲間「{hero_name}」: HP {hero_hp}/{hero_max_hp}
"""
        if enemy_name and enemy_hp is not None:
            context += f"敵「{enemy_name}」: HP {enemy_hp}\n"
            context += "\n戦闘中です。あなたのターンです。攻撃や支援行動をしてください。"
        else:
            context += "\n探索中です。状況に応じたコメントやアドバイスをしてください。"

        return await self.invoke_with_history(history, context)

    async def react_to_opening(self, hero_name: str) -> str:
        prompt = f"""\
あなたの仲間「{hero_name}」がようやく目を覚ましました。
あなたは{hero_name}のことを心配していました。
暗い森の入口にいます。リーナとしての最初の台詞を言ってください。
"""
        return await self.invoke(prompt)
