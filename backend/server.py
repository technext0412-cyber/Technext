from fastapi import FastAPI, APIRouter, HTTPException, Depends, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi.responses import StreamingResponse
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field, ConfigDict, EmailStr
from typing import List, Optional
import uuid
from datetime import datetime, timezone, timedelta
from passlib.context import CryptContext
from jose import JWTError, jwt
import io
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT, TA_CENTER

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

app = FastAPI()
api_router = APIRouter(prefix="/api")

security = HTTPBearer()
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

SECRET_KEY = os.environ.get('JWT_SECRET_KEY', 'technext-secret-key-2024')
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 1440

ADMIN_EMAIL = "support@technnext.com"
ADMIN_PASSWORD = "Test@0412"

SKILLS_LIST = [
    "Java", "Python", "JavaScript", "React", "Angular", "Vue.js", "Node.js",
    "Spring Boot", "Django", "Flask", "FastAPI", ".NET", "C#", "C++",
    "AWS", "Azure", "GCP", "Docker", "Kubernetes", "Jenkins", "GitLab CI",
    "Terraform", "Ansible", "DevOps", "CI/CD", "Microservices",
    "SQL", "PostgreSQL", "MySQL", "MongoDB", "Redis", "Elasticsearch",
    "Data Engineering", "ETL", "Spark", "Hadoop", "Kafka", "Airflow",
    "Machine Learning", "TensorFlow", "PyTorch", "Data Science",
    "Power BI", "Tableau", "Databricks", "Snowflake"
]

PROJECT_TEMPLATES = {
    "Java": "Developed enterprise-grade microservices architecture using Spring Boot and Java 11+, implementing RESTful APIs with JWT authentication, integrated with Oracle/MySQL databases, and deployed on AWS EC2/ECS. Implemented design patterns including Singleton, Factory, and Observer for scalable solutions.",
    "Python": "Built scalable backend services using Python (Django/Flask/FastAPI), implementing REST APIs with SQLAlchemy ORM, PostgreSQL integration, Redis caching, and Celery for asynchronous task processing. Deployed on AWS Lambda and EC2 with automated CI/CD pipelines.",
    "React": "Developed modern, responsive single-page applications using React.js with Redux/Context API for state management, integrated RESTful APIs using Axios, implemented React Hooks and functional components, and optimized performance with lazy loading and code splitting.",
    "AWS": "Architected and deployed cloud-native applications on AWS using services including EC2, S3, Lambda, RDS, DynamoDB, CloudWatch, and IAM. Implemented Infrastructure as Code using Terraform/CloudFormation and established CI/CD pipelines with CodePipeline.",
    "DevOps": "Implemented end-to-end DevOps practices including CI/CD pipelines using Jenkins/GitLab CI, containerization with Docker, orchestration with Kubernetes, infrastructure automation using Terraform/Ansible, and monitoring with Prometheus/Grafana.",
    "Data Engineering": "Designed and implemented scalable data pipelines using Apache Spark, Airflow, and Kafka for real-time and batch processing. Built ETL workflows processing terabytes of data, integrated with data warehouses (Snowflake/Redshift), and optimized query performance.",
    "Node.js": "Developed high-performance backend services using Node.js and Express.js, implemented RESTful and GraphQL APIs, integrated MongoDB/PostgreSQL databases, used Redis for caching, and deployed microservices on AWS/Azure with Docker containers.",
    "Azure": "Designed cloud solutions on Microsoft Azure utilizing Azure App Services, Azure Functions, Azure SQL Database, Cosmos DB, Azure DevOps for CI/CD, and Azure Monitor for observability. Implemented secure architectures with Azure Active Directory integration.",
    "Machine Learning": "Developed and deployed machine learning models using Python (scikit-learn, TensorFlow, PyTorch), performed feature engineering and model optimization, implemented MLOps pipelines for model versioning and deployment, and integrated ML APIs into production applications.",
    "Microservices": "Architected distributed microservices-based systems using Docker and Kubernetes, implemented service discovery with Consul/Eureka, API Gateway patterns, event-driven architecture with Kafka/RabbitMQ, and monitoring with ELK stack.",
    "SQL": "Designed complex database schemas and wrote optimized SQL queries for PostgreSQL/MySQL/Oracle, implemented stored procedures and triggers, performed query optimization and indexing strategies, and managed database migrations and backups.",
    "Angular": "Built enterprise web applications using Angular 12+, implemented reactive forms with validation, state management with NgRx, integrated RESTful services, implemented lazy loading modules, and ensured cross-browser compatibility.",
    "Docker": "Containerized applications using Docker, created multi-stage Dockerfiles for optimized images, managed container orchestration with Docker Compose and Kubernetes, implemented container security best practices, and established container registries.",
    "MongoDB": "Designed NoSQL database schemas for MongoDB, implemented aggregation pipelines for complex queries, optimized indexing strategies, managed replica sets and sharding for scalability, and integrated with backend services using Mongoose/Motor."
}

class UserSignup(BaseModel):
    email: EmailStr
    password: str
    full_name: str

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class Token(BaseModel):
    access_token: str
    token_type: str
    user_type: str
    user_data: dict

class ProfileData(BaseModel):
    model_config = ConfigDict(extra="ignore")
    full_name: str
    email: str
    phone_number: str
    total_experience: float
    relevant_experience: float
    primary_skill: str
    secondary_skills: List[str]
    expected_ctc: str
    notice_period: str
    preferred_location: str
    naukri_profile_url: str

class ProfileUpdate(BaseModel):
    full_name: Optional[str] = None
    phone_number: Optional[str] = None
    total_experience: Optional[float] = None
    relevant_experience: Optional[float] = None
    primary_skill: Optional[str] = None
    secondary_skills: Optional[List[str]] = None
    expected_ctc: Optional[str] = None
    notice_period: Optional[str] = None
    preferred_location: Optional[str] = None
    naukri_profile_url: Optional[str] = None

class NaukriUpdateResponse(BaseModel):
    message: str
    last_updated: str
    status: str

class ResumeGenerateResponse(BaseModel):
    message: str
    resume_id: str

class DashboardStats(BaseModel):
    total_candidates: int
    updated_today: int
    pending_update: int
    resume_generated: int

class CandidateRow(BaseModel):
    model_config = ConfigDict(extra="ignore")
    user_id: str
    full_name: str
    email: str
    primary_skill: str
    total_experience: float
    naukri_last_updated: Optional[str] = None
    status: str
    has_resume: bool
    resume_id: Optional[str] = None

def verify_password(plain_password, hashed_password):
    return pwd_context.verify(plain_password, hashed_password)

def get_password_hash(password):
    return pwd_context.hash(password)

def create_access_token(data: dict):
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)):
    token = credentials.credentials
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        user_id: str = payload.get("sub")
        if user_id is None:
            raise HTTPException(status_code=401, detail="Invalid token")
        return payload
    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid token")

def get_naukri_status(last_updated_str: Optional[str]) -> str:
    if not last_updated_str:
        return "red"
    last_updated = datetime.fromisoformat(last_updated_str)
    days_diff = (datetime.now(timezone.utc) - last_updated).days
    if days_diff < 7:
        return "green"
    elif days_diff <= 15:
        return "yellow"
    else:
        return "red"

def generate_resume_pdf(profile_data: dict) -> bytes:
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4, rightMargin=20*mm, leftMargin=20*mm, topMargin=15*mm, bottomMargin=15*mm)
    
    story = []
    styles = getSampleStyleSheet()
    
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=24,
        textColor=colors.HexColor('#0056D2'),
        spaceAfter=6,
        alignment=TA_CENTER,
        fontName='Helvetica-Bold'
    )
    
    section_style = ParagraphStyle(
        'SectionTitle',
        parent=styles['Heading2'],
        fontSize=14,
        textColor=colors.HexColor('#0056D2'),
        spaceBefore=12,
        spaceAfter=6,
        fontName='Helvetica-Bold',
        borderWidth=1,
        borderColor=colors.HexColor('#E2E8F0'),
        borderPadding=3
    )
    
    normal_style = ParagraphStyle(
        'CustomNormal',
        parent=styles['Normal'],
        fontSize=10,
        leading=14,
        textColor=colors.HexColor('#0F172A')
    )
    
    contact_style = ParagraphStyle(
        'Contact',
        parent=styles['Normal'],
        fontSize=9,
        alignment=TA_CENTER,
        textColor=colors.HexColor('#64748B')
    )
    
    story.append(Paragraph(profile_data['full_name'].upper(), title_style))
    story.append(Spacer(1, 3*mm))
    
    contact_info = f"{profile_data['email']} | {profile_data['phone_number']} | {profile_data['preferred_location']}"
    story.append(Paragraph(contact_info, contact_style))
    story.append(Spacer(1, 8*mm))
    
    story.append(Paragraph("PROFESSIONAL SUMMARY", section_style))
    story.append(Spacer(1, 3*mm))
    summary = f"Results-driven {profile_data['primary_skill']} professional with {profile_data['total_experience']} years of total experience and {profile_data['relevant_experience']} years of relevant expertise. Proven track record in delivering high-quality solutions, strong technical skills, and ability to adapt to new technologies quickly. Currently seeking opportunities with expected CTC of {profile_data['expected_ctc']} and available to join within {profile_data['notice_period']}."
    story.append(Paragraph(summary, normal_style))
    story.append(Spacer(1, 6*mm))
    
    story.append(Paragraph("CORE COMPETENCIES", section_style))
    story.append(Spacer(1, 3*mm))
    skills_data = [[profile_data['primary_skill'] + " (Primary)"]] + [[skill] for skill in profile_data['secondary_skills'][:8]]
    skills_table = Table(skills_data, colWidths=[170*mm])
    skills_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#F1F5F9')),
        ('TEXTCOLOR', (0, 0), (-1, -1), colors.HexColor('#0F172A')),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 9),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
        ('TOPPADDING', (0, 0), (-1, -1), 6),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#E2E8F0'))
    ]))
    story.append(skills_table)
    story.append(Spacer(1, 6*mm))
    
    story.append(Paragraph("PROFESSIONAL EXPERIENCE & PROJECTS", section_style))
    story.append(Spacer(1, 3*mm))
    
    primary_project = PROJECT_TEMPLATES.get(profile_data['primary_skill'], PROJECT_TEMPLATES["Java"])
    story.append(Paragraph(f"<b>Project 1: {profile_data['primary_skill']} Development</b>", normal_style))
    story.append(Spacer(1, 2*mm))
    story.append(Paragraph(primary_project, normal_style))
    story.append(Spacer(1, 4*mm))
    
    for i, skill in enumerate(profile_data['secondary_skills'][:2], 2):
        if skill in PROJECT_TEMPLATES:
            story.append(Paragraph(f"<b>Project {i}: {skill} Implementation</b>", normal_style))
            story.append(Spacer(1, 2*mm))
            story.append(Paragraph(PROJECT_TEMPLATES[skill], normal_style))
            story.append(Spacer(1, 4*mm))
    
    story.append(Spacer(1, 6*mm))
    story.append(Paragraph("EDUCATION & CERTIFICATIONS", section_style))
    story.append(Spacer(1, 3*mm))
    story.append(Paragraph("Bachelor of Technology in Computer Science / Relevant Field", normal_style))
    story.append(Paragraph("Relevant certifications in " + ", ".join(profile_data['secondary_skills'][:3]), normal_style))
    story.append(Spacer(1, 10*mm))
    
    footer_style = ParagraphStyle(
        'Footer',
        parent=styles['Normal'],
        fontSize=7,
        textColor=colors.HexColor('#64748B'),
        alignment=TA_CENTER,
        borderWidth=1,
        borderColor=colors.HexColor('#E2E8F0'),
        borderPadding=4,
        backColor=colors.HexColor('#F8FAFC')
    )
    story.append(Paragraph("Profile managed and resume generated through TechNext internal automation system.", footer_style))
    story.append(Paragraph("TechNext Candidate Automation Portal | www.technnext.com", footer_style))
    
    doc.build(story)
    buffer.seek(0)
    return buffer.getvalue()

@api_router.get("/")
async def root():
    return {"message": "TechNext Candidate Automation Portal API"}

@api_router.get("/skills")
async def get_skills():
    return {"skills": SKILLS_LIST}

@api_router.post("/auth/signup", response_model=Token)
async def signup(user: UserSignup):
    existing_user = await db.users.find_one({"email": user.email}, {"_id": 0})
    if existing_user:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    user_id = str(uuid.uuid4())
    hashed_password = get_password_hash(user.password)
    
    user_doc = {
        "user_id": user_id,
        "email": user.email,
        "password": hashed_password,
        "full_name": user.full_name,
        "user_type": "candidate",
        "created_at": datetime.now(timezone.utc).isoformat()
    }
    await db.users.insert_one(user_doc)
    
    profile_doc = {
        "user_id": user_id,
        "full_name": user.full_name,
        "email": user.email,
        "phone_number": "",
        "total_experience": 0.0,
        "relevant_experience": 0.0,
        "primary_skill": "",
        "secondary_skills": [],
        "expected_ctc": "",
        "notice_period": "",
        "preferred_location": "",
        "naukri_profile_url": "",
        "naukri_last_updated": None,
        "has_resume": False,
        "resume_id": None
    }
    await db.profiles.insert_one(profile_doc)
    
    access_token = create_access_token({"sub": user_id, "email": user.email, "type": "candidate"})
    
    return Token(
        access_token=access_token,
        token_type="bearer",
        user_type="candidate",
        user_data={"user_id": user_id, "email": user.email, "full_name": user.full_name}
    )

@api_router.post("/auth/login", response_model=Token)
async def login(credentials: UserLogin):
    if credentials.email == ADMIN_EMAIL and credentials.password == ADMIN_PASSWORD:
        access_token = create_access_token({"sub": "admin", "email": ADMIN_EMAIL, "type": "admin"})
        return Token(
            access_token=access_token,
            token_type="bearer",
            user_type="admin",
            user_data={"email": ADMIN_EMAIL, "full_name": "Admin"}
        )
    
    user = await db.users.find_one({"email": credentials.email}, {"_id": 0})
    if not user or not verify_password(credentials.password, user["password"]):
        raise HTTPException(status_code=401, detail="Invalid email or password")
    
    access_token = create_access_token({"sub": user["user_id"], "email": user["email"], "type": "candidate"})
    
    return Token(
        access_token=access_token,
        token_type="bearer",
        user_type="candidate",
        user_data={"user_id": user["user_id"], "email": user["email"], "full_name": user["full_name"]}
    )

@api_router.get("/profile", response_model=ProfileData)
async def get_profile(current_user: dict = Depends(get_current_user)):
    if current_user["type"] != "candidate":
        raise HTTPException(status_code=403, detail="Access denied")
    
    profile = await db.profiles.find_one({"user_id": current_user["sub"]}, {"_id": 0})
    if not profile:
        raise HTTPException(status_code=404, detail="Profile not found")
    
    return ProfileData(**profile)

@api_router.put("/profile")
async def update_profile(profile_update: ProfileUpdate, current_user: dict = Depends(get_current_user)):
    if current_user["type"] != "candidate":
        raise HTTPException(status_code=403, detail="Access denied")
    
    update_data = {k: v for k, v in profile_update.model_dump().items() if v is not None}
    if not update_data:
        raise HTTPException(status_code=400, detail="No data to update")
    
    result = await db.profiles.update_one(
        {"user_id": current_user["sub"]},
        {"$set": update_data}
    )
    
    if result.modified_count == 0:
        raise HTTPException(status_code=404, detail="Profile not found")
    
    return {"message": "Profile updated successfully"}

@api_router.post("/naukri/update", response_model=NaukriUpdateResponse)
async def update_naukri_profile(current_user: dict = Depends(get_current_user)):
    if current_user["type"] != "candidate":
        raise HTTPException(status_code=403, detail="Access denied")
    
    current_time = datetime.now(timezone.utc).isoformat()
    
    result = await db.profiles.update_one(
        {"user_id": current_user["sub"]},
        {"$set": {"naukri_last_updated": current_time}}
    )
    
    if result.modified_count == 0:
        raise HTTPException(status_code=404, detail="Profile not found")
    
    return NaukriUpdateResponse(
        message="Naukri profile update recorded successfully",
        last_updated=current_time,
        status="green"
    )

@api_router.post("/resume/generate", response_model=ResumeGenerateResponse)
async def generate_resume(current_user: dict = Depends(get_current_user)):
    if current_user["type"] != "candidate":
        raise HTTPException(status_code=403, detail="Access denied")
    
    profile = await db.profiles.find_one({"user_id": current_user["sub"]}, {"_id": 0})
    if not profile:
        raise HTTPException(status_code=404, detail="Profile not found")
    
    if not profile.get("primary_skill") or not profile.get("secondary_skills"):
        raise HTTPException(status_code=400, detail="Please complete your profile before generating resume")
    
    resume_id = str(uuid.uuid4())
    pdf_data = generate_resume_pdf(profile)
    
    resume_doc = {
        "resume_id": resume_id,
        "user_id": current_user["sub"],
        "pdf_data": pdf_data,
        "generated_at": datetime.now(timezone.utc).isoformat()
    }
    await db.resumes.insert_one(resume_doc)
    
    await db.profiles.update_one(
        {"user_id": current_user["sub"]},
        {"$set": {"has_resume": True, "resume_id": resume_id}}
    )
    
    return ResumeGenerateResponse(
        message="Resume generated successfully",
        resume_id=resume_id
    )

@api_router.get("/resume/download/{resume_id}")
async def download_resume(resume_id: str, current_user: dict = Depends(get_current_user)):
    resume = await db.resumes.find_one({"resume_id": resume_id}, {"_id": 0})
    if not resume:
        raise HTTPException(status_code=404, detail="Resume not found")
    
    if current_user["type"] == "candidate" and resume["user_id"] != current_user["sub"]:
        raise HTTPException(status_code=403, detail="Access denied")
    
    profile = await db.profiles.find_one({"user_id": resume["user_id"]}, {"_id": 0})
    filename = f"{profile['full_name'].replace(' ', '_')}_Resume.pdf"
    
    return StreamingResponse(
        io.BytesIO(resume["pdf_data"]),
        media_type="application/pdf",
        headers={"Content-Disposition": f"attachment; filename={filename}"}
    )

@api_router.get("/admin/stats", response_model=DashboardStats)
async def get_admin_stats(current_user: dict = Depends(get_current_user)):
    if current_user["type"] != "admin":
        raise HTTPException(status_code=403, detail="Access denied")
    
    total_candidates = await db.profiles.count_documents({})
    
    today_start = datetime.now(timezone.utc).replace(hour=0, minute=0, second=0, microsecond=0)
    updated_today = await db.profiles.count_documents({
        "naukri_last_updated": {"$gte": today_start.isoformat()}
    })
    
    cutoff_date = (datetime.now(timezone.utc) - timedelta(days=15)).isoformat()
    pending_update = await db.profiles.count_documents({
        "$or": [
            {"naukri_last_updated": {"$lt": cutoff_date}},
            {"naukri_last_updated": None}
        ]
    })
    
    resume_generated = await db.profiles.count_documents({"has_resume": True})
    
    return DashboardStats(
        total_candidates=total_candidates,
        updated_today=updated_today,
        pending_update=pending_update,
        resume_generated=resume_generated
    )

@api_router.get("/admin/candidates", response_model=List[CandidateRow])
async def get_all_candidates(current_user: dict = Depends(get_current_user)):
    if current_user["type"] != "admin":
        raise HTTPException(status_code=403, detail="Access denied")
    
    candidates = await db.profiles.find({}, {"_id": 0}).to_list(1000)
    
    result = []
    for candidate in candidates:
        status = get_naukri_status(candidate.get("naukri_last_updated"))
        result.append(CandidateRow(
            user_id=candidate["user_id"],
            full_name=candidate["full_name"],
            email=candidate["email"],
            primary_skill=candidate.get("primary_skill", "N/A"),
            total_experience=candidate.get("total_experience", 0.0),
            naukri_last_updated=candidate.get("naukri_last_updated"),
            status=status,
            has_resume=candidate.get("has_resume", False),
            resume_id=candidate.get("resume_id")
        ))
    
    return result

app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()