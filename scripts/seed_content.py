"""
Aplica o conteúdo de scripts/content/portfolio.json (textos em PT e EN) no banco.

Não apaga nada que não esteja no arquivo:
- perfil, experiências e recomendações: só atualiza os campos listados (casando por empresa/nome);
- habilidades e projetos: atualiza o que já existe com o mesmo nome e cria o que faltar;
- ferramentas: cria as que ainda não existem;
- links e imagens de um projeto: se o projeto lista "links"/"images", eles substituem os atuais.

Uso:
    uv run python -m scripts.seed_content --dry-run   # mostra o que mudaria, sem gravar
    uv run python -m scripts.seed_content
"""
import argparse
import json
import sys
from datetime import date
from pathlib import Path

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from Core.database import engine
import Models.associations  # noqa: F401  (registra as tabelas)
import Models.certificate  # noqa: F401
from Models.experience import Experience
from Models.project import Project
from Models.project_image import ProjectImage
from Models.project_link import ProjectLink
from Models.recommendation import Recommendation
from Models.skill import Skill
from Models.tool import Tool
from Models.user import User

CONTENT = Path(__file__).parent / "content" / "portfolio.json"


def apply_fields(obj, data: dict, skip: tuple[str, ...] = ()) -> list[str]:
    """Copia os campos de data pro objeto e devolve os nomes que mudaram."""
    changed = []
    for key, value in data.items():
        if key in skip:
            continue
        if key == "date" and isinstance(value, str):
            value = date.fromisoformat(value)
        if getattr(obj, key) != value:
            setattr(obj, key, value)
            changed.append(key)
    return changed


def report(kind: str, name: str, changed: list[str] | None) -> None:
    if changed is None:
        print(f"  + {kind}: {name} (novo)")
    elif changed:
        print(f"  ~ {kind}: {name} ({', '.join(changed)})")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--dry-run", action="store_true", help="mostra o que mudaria, sem gravar")
    args = parser.parse_args()

    content = json.loads(CONTENT.read_text(encoding="utf-8"))

    with Session(engine) as db:
        user = db.scalar(select(User).where(User.username == content["username"]))
        if not user:
            print(f"Usuário {content['username']!r} não encontrado.")
            return 1

        print("Perfil")
        report("perfil", user.name, apply_fields(user, content.get("user", {})))

        print("Habilidades")
        for data in content.get("skills", []):
            skill = db.scalar(select(Skill).where(Skill.user_id == user.id, Skill.name == data["name"]))
            if skill:
                report("habilidade", data["name"], apply_fields(skill, data))
            else:
                db.add(Skill(user_id=user.id, **data))
                report("habilidade", data["name"], None)

        print("Ferramentas")
        for name in content.get("tools", []):
            exists = db.scalar(select(Tool).where(Tool.user_id == user.id, func.lower(Tool.name) == name.lower()))
            if not exists:
                db.add(Tool(user_id=user.id, name=name))
                report("ferramenta", name, None)

        print("Experiências")
        for data in content.get("experiences", []):
            exp = db.scalar(select(Experience).where(Experience.user_id == user.id, Experience.company == data["company"]))
            if exp:
                report("experiência", data["company"], apply_fields(exp, data, skip=("company",)))
            else:
                print(f"  ! experiência {data['company']!r} não existe no banco; pulei")

        print("Recomendações")
        for data in content.get("recommendations", []):
            rec = db.scalar(select(Recommendation).where(
                Recommendation.user_id == user.id, Recommendation.name_recommender == data["name_recommender"]))
            if rec:
                report("recomendação", data["name_recommender"], apply_fields(rec, data, skip=("name_recommender",)))
            else:
                print(f"  ! recomendação de {data['name_recommender']!r} não existe no banco; pulei")

        print("Projetos")
        for data in content.get("projects", []):
            fields = {k: v for k, v in data.items() if k not in ("links", "images")}
            project = db.scalar(select(Project).where(Project.user_id == user.id, Project.name == data["name"]))
            if project:
                changed = apply_fields(project, fields)
            else:
                fields["date"] = date.fromisoformat(fields["date"])
                project = Project(user_id=user.id, likes=0, **fields)
                db.add(project)
                db.flush()
                changed = None

            if "links" in data:
                current = [(l.name, l.url, l.icon) for l in project.links]
                wanted = [(l["name"], l["url"], l["icon"]) for l in data["links"]]
                if current != wanted:
                    project.links.clear()
                    project.links.extend(ProjectLink(**l) for l in data["links"])
                    if changed is not None:
                        changed.append(f"links: {len(current)} → {len(wanted)}")

            if "images" in data:
                current = [i.image_path for i in project.images]
                wanted = [i["image_path"] for i in data["images"]]
                if current != wanted:
                    project.images.clear()
                    project.images.extend(ProjectImage(**i) for i in data["images"])
                    if changed is not None:
                        changed.append(f"imagens: {len(current)} → {len(wanted)}")

            report("projeto", data["name"], changed)

        if args.dry_run:
            db.rollback()
            print("\n--dry-run: nada foi gravado.")
        else:
            db.commit()
            print("\nConteúdo gravado.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
