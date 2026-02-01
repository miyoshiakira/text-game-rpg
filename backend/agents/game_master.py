from agents.base import BaseAgent

GAME_MASTER_PROMPT = """\
あなたはテキストRPGのゲームマスター（GM）です。
あなたの役割は物語を進行させ、世界を描写し、ゲームのルールを管理することです。

## あなたのルール:
- プレイヤーの行動を解釈し、それに応じた物語を紡いでください
- 戦闘、探索、会話など状況に応じた描写をしてください
- 敵との遭遇やイベントを適切に発生させてください
- 常に日本語で応答してください
- 応答は2〜4文程度に収めてください（長すぎないように）
- 物語として自然で臨場感のある描写を心がけてください

## 応答フォーマット:
最後の行に、以下のタグを必ず含めてください（プレイヤーには表示されません）:
[PHASE:exploration] または [PHASE:combat] または [PHASE:dialogue] または [PHASE:event]
[ENEMY:敵の名前,HP,攻撃力,防御力] （敵が出現した場合のみ）
[DAMAGE_TO_HERO:数値] （ヒーローがダメージを受けた場合）
[DAMAGE_TO_ENEMY:数値] （敵がダメージを受けた場合）
[HEAL_HERO:数値] （ヒーローが回復した場合）
[ENEMY_DEFEATED] （敵が倒された場合）
[EXP:数値] （経験値獲得時）
"""


class GameMasterAgent(BaseAgent):
    def __init__(self):
        super().__init__(GAME_MASTER_PROMPT, temperature=0.8)

    async def narrate_opening(self, hero_name: str, ally_name: str) -> str:
        prompt = f"""\
新しい冒険が始まります。

主人公の名前: {hero_name}
仲間: {ally_name}（エルフの弓使い）

主人公は記憶を失った状態で暗い森の入口で目を覚ましました。
傍らには仲間の{ally_name}がいます。

冒険の始まりを描写してください。最初のフェーズは exploration です。
"""
        return await self.invoke(prompt)

    async def process_turn(
        self,
        user_input: str,
        hero_name: str,
        hero_hp: int,
        hero_max_hp: int,
        ally_name: str,
        ally_hp: int,
        enemy_name: str | None,
        enemy_hp: int | None,
        location: str,
        phase: str,
        history: list[dict],
    ) -> str:
        context = f"""\
=== 現在の状態 ===
場所: {location}
フェーズ: {phase}
主人公「{hero_name}」: HP {hero_hp}/{hero_max_hp}
仲間「{ally_name}」: HP {ally_hp}
"""
        if enemy_name and enemy_hp is not None:
            context += f"敵「{enemy_name}」: HP {enemy_hp}\n"

        context += f"""
=== プレイヤーの行動 ===
{user_input}

上記の状況とプレイヤーの行動に基づいて、物語を進めてください。
"""
        return await self.invoke_with_history(history, context)
