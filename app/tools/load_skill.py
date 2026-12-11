from app.services.skill_service import get_skill_instructions


def load_skill(skill_name: str) -> str:
    """
    Load the complete instructions of a relevant skill
    before performing its associated task.

    Args:
        skill_name: Exact name of the skill to load.
    """

    print(f"[SKILL] Loading: {skill_name}")

    return get_skill_instructions(skill_name)