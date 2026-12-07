from pathlib import Path
import frontmatter
import json


SKILLS_DIR = Path(__file__).resolve().parents[1] / "skills"


def discover_skills():
    skills = {}

    for path in sorted(SKILLS_DIR.glob("*/SKILL.md")):

        skill = frontmatter.load(path)

        name = skill.metadata["name"]
        description = skill.metadata["description"]

        if name != path.parent.name:
            raise ValueError(f"Invalid skill name: {name}")

        skills[name] = {
            "name": name,
            "description": description,
            "path": path
        }

    return skills


SKILLS = discover_skills()


def get_skill_catalog() -> str:

    catalog = [
        {
            "name": skill["name"],
            "description": skill["description"]
        }
        for skill in SKILLS.values()
    ]

    return json.dumps(catalog, indent=2)


def get_skill_instructions(skill_name: str) -> str:

    if skill_name not in SKILLS:
        return f"Error: Skill '{skill_name}' not found."

    path = SKILLS[skill_name]["path"]

    skill = frontmatter.load(path)

    return skill.content