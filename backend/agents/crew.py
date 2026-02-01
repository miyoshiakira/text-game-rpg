"""
CrewAI integration for multi-agent collaboration tasks.

Used for complex scenarios like quest generation and battle strategy planning.
"""

import logging

import config

logger = logging.getLogger(__name__)

try:
    from crewai import Agent, Task, Crew, Process, LLM
    CREWAI_AVAILABLE = True
except ImportError:
    CREWAI_AVAILABLE = False
    logger.warning("crewai is not installed. Quest generation feature disabled.")


def _get_crewai_llm() -> LLM:
    return LLM(
        model=f"ollama/{config.MODEL_NAME}",
        base_url=config.OLLAMA_BASE_URL,
    )


def create_quest_crew() -> Crew:
    """Create a CrewAI crew for generating side quests."""
    llm = _get_crewai_llm()

    quest_designer = Agent(
        role="クエストデザイナー",
        goal="プレイヤーの状況に合った面白いサイドクエストを設計する",
        backstory=(
            "あなたは経験豊富なゲームデザイナーです。"
            "プレイヤーが楽しめる適切な難易度のクエストを作ります。"
        ),
        llm=llm,
        verbose=False,
    )

    story_writer = Agent(
        role="ストーリーライター",
        goal="クエストに魅力的な物語と台詞を付ける",
        backstory=(
            "あなたは才能ある物語作家です。"
            "短くも心に残る物語を紡ぎます。"
        ),
        llm=llm,
        verbose=False,
    )

    design_task = Task(
        description=(
            "プレイヤーの現在の状況に基づいてクエストを設計してください。\n"
            "状況: {context}\n"
            "クエストの目的、敵、報酬を含めてください。"
        ),
        agent=quest_designer,
        expected_output="クエスト名、目的、想定される敵、報酬の概要",
    )

    story_task = Task(
        description=(
            "設計されたクエストに基づいて、"
            "ゲームマスターが読み上げる導入ナレーションを書いてください。"
            "2〜3文で簡潔に。"
        ),
        agent=story_writer,
        expected_output="クエスト導入のナレーション（日本語、2〜3文）",
    )

    return Crew(
        agents=[quest_designer, story_writer],
        tasks=[design_task, story_task],
        process=Process.sequential,
        verbose=False,
    )


def create_battle_strategy_crew() -> Crew:
    """Create a CrewAI crew for planning enemy battle strategies."""
    llm = _get_crewai_llm()

    tactician = Agent(
        role="戦術家",
        goal="敵側の最適な戦闘戦術を考案する",
        backstory="あなたは戦場を知り尽くした軍師です。",
        llm=llm,
        verbose=False,
    )

    narrator = Agent(
        role="戦闘描写家",
        goal="戦術を臨場感ある描写に変換する",
        backstory="あなたは戦闘シーンの描写に長けた語り部です。",
        llm=llm,
        verbose=False,
    )

    tactics_task = Task(
        description=(
            "以下の戦闘状況で敵の戦術を考えてください。\n"
            "状況: {context}\n"
            "敵の行動パターンを提案してください。"
        ),
        agent=tactician,
        expected_output="敵の戦術（攻撃パターン、弱点活用など）",
    )

    narration_task = Task(
        description="提案された戦術を戦闘描写に変換してください。1〜2文で。",
        agent=narrator,
        expected_output="戦闘描写のナレーション（日本語、1〜2文）",
    )

    return Crew(
        agents=[tactician, narrator],
        tasks=[tactics_task, narration_task],
        process=Process.sequential,
        verbose=False,
    )


async def generate_quest(context: str) -> str:
    """Generate a new quest using CrewAI."""
    if not CREWAI_AVAILABLE:
        return "新たな噂を耳にした...どこかに隠された宝があるらしい。（CrewAI未インストール）"
    try:
        crew = create_quest_crew()
        result = crew.kickoff(inputs={"context": context})
        return str(result)
    except Exception as e:
        logger.warning("CrewAI quest generation failed: %s", e)
        return "新たな噂を耳にした...どこかに隠された宝があるらしい。"


async def generate_battle_strategy(context: str) -> str:
    """Generate enemy battle strategy using CrewAI."""
    if not CREWAI_AVAILABLE:
        return "敵は攻撃の構えを取った！"
    try:
        crew = create_battle_strategy_crew()
        result = crew.kickoff(inputs={"context": context})
        return str(result)
    except Exception as e:
        logger.warning("CrewAI battle strategy failed: %s", e)
        return "敵は攻撃の構えを取った！"
