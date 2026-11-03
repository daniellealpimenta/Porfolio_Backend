from sqlalchemy.orm import Session
from uuid import UUID
from datetime import date
from Models.user import User
from Models.project import Project
from Models.skill import Skill
from Models.tool import Tool
from Models.experience import Experience
from Models.certificate import Certificate
from Models.recommendation import Recommendation
from Models.project_image import ProjectImage
from Models.project_link import ProjectLink
import Models.associations
from fastapi import HTTPException

class SystemService:
    def __init__(self, db: Session):
        self.db = db

    @staticmethod
    def _normalize_category(raw: str) -> str:
        val = (raw or '').lower()
        if 'mobile' in val:
            return 'Mobile'
        if 'front' in val:
            return 'FrontEnd'
        if 'back' in val:
            return 'BackEnd'
        if 'full' in val:
            return 'FullStack'
        if 'data' in val:
            return 'DataScience'
        if 'game' in val:
            return 'GameDev'
        return 'Other'

    def export_system_data(self, user_id: UUID):
        user = self.db.query(User).filter(User.id == user_id).first()
        if not user:
            raise HTTPException(status_code=404, detail="Usuário não encontrado")
            
        projects = self.db.query(Project).filter(Project.user_id == user_id).all()
        skills = self.db.query(Skill).filter(Skill.user_id == user_id).all()
        tools = self.db.query(Tool).filter(Tool.user_id == user_id).all()
        experiences = self.db.query(Experience).filter(Experience.user_id == user_id).all()
        certificates = self.db.query(Certificate).filter(Certificate.user_id == user_id).all()
        recommendations = self.db.query(Recommendation).filter(Recommendation.user_id == user_id).all()
        
        return {
            "projects": [
                {
                    "name": p.name,
                    "categories": p.categories,
                    "date": str(p.date) if p.date else None,
                    "likes": p.likes,
                    "description": p.description,
                    "name_en": p.name_en,
                    "description_en": p.description_en,
                    "links": [
                        {"name": l.name, "url": l.url, "icon": l.icon} for l in p.links
                    ]
                } for p in projects
            ],
            "skills": [
                {
                    "name": s.name,
                    "description": s.description,
                    "name_en": s.name_en,
                    "description_en": s.description_en
                } for s in skills
            ],
            "tools": [{"name": t.name, "icon_url": t.icon_url} for t in tools],
            "experiences": [
                {
                    "id": str(e.id),
                    "position": e.position,
                    "company": e.company,
                    "description": e.description,
                    "position_en": e.position_en,
                    "description_en": e.description_en,
                    "start_date": str(e.start_date) if e.start_date else None,
                    "exit_date": str(e.exit_date) if e.exit_date else None,
                    "image_url": e.image_url
                } for e in experiences
            ],
            "certificates": [
                {
                    "name_course": c.name_course,
                    "plataform": c.plataform,
                    "workload": c.workload,
                    "issue_date": str(c.issue_date) if c.issue_date else None,
                    "digital_certificate_url": c.digital_certificate_url,
                    "description": c.description,
                    "description_en": c.description_en
                } for c in certificates
            ],
            "recommendations": [
                {
                    "name_recommender": r.name_recommender,
                    "description": r.description,
                    "description_en": r.description_en,
                    "linkedin_recommender_url": r.linkedin_recommender_url,
                    "recommender_avatar_url": r.recommender_avatar_url,
                    "date": str(r.date) if r.date else None,
                    "experience_id": str(r.experience_id) if r.experience_id else None
                } for r in recommendations
            ]
        }

    def import_system_data(self, user_id: UUID, data: dict):
        user = self.db.query(User).filter(User.id == user_id).first()
        if not user:
            raise HTTPException(status_code=404, detail="Usuário não encontrado")
        
        try:
            # Projetos
            if 'projects' in data:
                self.db.query(Project).filter(Project.user_id == user_id).delete()
                for p in data['projects']:
                    # Aceita tanto o formato novo (lista "categories") quanto o
                    # antigo (uma "category"/"cat" só), pra continuar lendo backups antigos.
                    raw_cats = p.get('categories')
                    if not raw_cats:
                        single = p.get('category') or p.get('cat')
                        raw_cats = [single] if single else ['Other']

                    valid_cats = [self._normalize_category(c) for c in raw_cats]
                    valid_cats = list(dict.fromkeys(valid_cats))  # remove duplicatas, preserva ordem

                    new_p = Project(
                        user_id=user_id,
                        name=p.get('name') or p.get('title', ''),
                        categories=valid_cats,
                        date=date.fromisoformat(p.get('date')) if p.get('date') else date.today(),
                        likes=p.get('likes', 0),
                        description=p.get('description'),
                        name_en=p.get('name_en'),
                        description_en=p.get('description_en')
                    )
                    self.db.add(new_p)
                    self.db.flush()

                    for l in p.get('links', []):
                        if l.get('name') and l.get('url') and l.get('icon'):
                            self.db.add(ProjectLink(
                                project_id=new_p.id,
                                name=l['name'],
                                url=l['url'],
                                icon=l['icon']
                            ))
            
            # Habilidades
            if 'skills' in data:
                self.db.query(Skill).filter(Skill.user_id == user_id).delete()
                for s in data['skills']:
                    new_s = Skill(
                        user_id=user_id,
                        name=s.get('name', ''),
                        description=s.get('description') or s.get('desc', ''),
                        name_en=s.get('name_en'),
                        description_en=s.get('description_en')
                    )
                    self.db.add(new_s)
                    
            # Ferramentas (por usuário)
            if 'tools' in data:
                self.db.query(Tool).filter(Tool.user_id == user_id).delete()
                for t in data['tools']:
                    t_name = t.get('name', '')
                    if t_name:
                        new_t = Tool(user_id=user_id, name=t_name, icon_url=t.get('icon_url'))
                        self.db.add(new_t)
                    
            # Experiências
            exp_mapping = {}
            if 'experiences' in data:
                self.db.query(Recommendation).filter(Recommendation.user_id == user_id).delete()
                self.db.query(Experience).filter(Experience.user_id == user_id).delete()
                self.db.flush()
                
                for e in data['experiences']:
                    st_date_str = e.get('start_date') or f"{e.get('year', '2024')}-01-01"
                    ex_date_str = e.get('exit_date')
                    new_e = Experience(
                        user_id=user_id,
                        position=e.get('position') or e.get('title', 'Desenvolvedor'),
                        company=e.get('company', 'Empresa Oculta'),
                        description=e.get('description') or e.get('desc', ''),
                        position_en=e.get('position_en'),
                        description_en=e.get('description_en'),
                        start_date=date.fromisoformat(st_date_str),
                        exit_date=date.fromisoformat(ex_date_str) if ex_date_str else None,
                        image_url=e.get('image_url')
                    )
                    self.db.add(new_e)
                    self.db.flush()
                    if 'id' in e:
                        exp_mapping[e['id']] = new_e.id

            # Certificados
            if 'certificates' in data:
                self.db.query(Certificate).filter(Certificate.user_id == user_id).delete()
                for i, c in enumerate(data['certificates']):
                    new_c = Certificate(
                        user_id=user_id,
                        name_course=c.get('name_course') or c.get('title', ''),
                        plataform=c.get('plataform') or c.get('issuer', 'N/A'),
                        workload=c.get('workload', 0),
                        issue_date=date.fromisoformat(c.get('issue_date')) if c.get('issue_date') else date.today(),
                        digital_certificate_url=c.get('digital_certificate_url') or c.get('url') or f"http://cert.fake/{i}",
                        description=c.get('description'),
                        description_en=c.get('description_en')
                    )
                    self.db.add(new_c)

            # Depoimentos (Recommendations)
            if 'recommendations' in data:
                if 'experiences' not in data:
                     self.db.query(Recommendation).filter(Recommendation.user_id == user_id).delete()
                
                first_exp = self.db.query(Experience).filter(Experience.user_id == user_id).first()
                for r in data['recommendations']:
                    mapped_exp_id = exp_mapping.get(r.get('experience_id'))
                    if not mapped_exp_id and first_exp:
                        mapped_exp_id = first_exp.id
                        
                    if mapped_exp_id:
                        new_r = Recommendation(
                            user_id=user_id,
                            experience_id=mapped_exp_id,
                            name_recommender=r.get('name_recommender') or r.get('name', ''),
                            description=r.get('description') or r.get('quote', ''),
                            description_en=r.get('description_en'),
                            linkedin_recommender_url=r.get('linkedin_recommender_url'),
                            recommender_avatar_url=r.get('recommender_avatar_url'),
                            date=date.fromisoformat(r.get('date')) if r.get('date') else date.today()
                        )
                        self.db.add(new_r)
            
            self.db.commit()
            return {"detail": "Sistema atualizado com sucesso"}
            
        except Exception as e:
            self.db.rollback()
            raise HTTPException(status_code=400, detail=f"Erro ao processar JSON: {str(e)}")
