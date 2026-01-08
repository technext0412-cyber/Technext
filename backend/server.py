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
from docx import Document
from docx.shared import Pt, RGBColor, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
import resend
import asyncio
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger
import pytz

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

ADMIN_EMAIL = os.environ.get('ADMIN_EMAIL', 'support@technnext.com')
ADMIN_PASSWORD = os.environ.get('ADMIN_PASSWORD', 'Test@0412')

# Email Configuration
RESEND_API_KEY = os.environ.get('RESEND_API_KEY', '')
SENDER_EMAIL = os.environ.get('SENDER_EMAIL', 'onboarding@resend.dev')
if RESEND_API_KEY:
    resend.api_key = RESEND_API_KEY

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

class Education(BaseModel):
    university: str
    college: str
    department: str
    cgpa: float
    start_year: int
    passout_year: int

class WorkExperience(BaseModel):
    company: str
    designation: str
    from_date: str
    to_date: str
    responsibilities: List[str] = []

class TechnicalSkills(BaseModel):
    operating_system: str = "WINDOWS FAMILY"
    rdbms: str = ""
    etl_tools: str = ""
    reporting_tools: str = ""
    query_language: str = ""

class Project(BaseModel):
    title: str
    role: str
    environment: str
    responsibilities: List[str]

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
    education: List[Education] = []
    work_experience: List[WorkExperience] = []
    technical_skills: Optional[TechnicalSkills] = None
    projects: List[Project] = []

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
    candidate_status: Optional[str] = None
    education: Optional[List[Education]] = None
    work_experience: Optional[List[WorkExperience]] = None
    technical_skills: Optional[TechnicalSkills] = None
    projects: Optional[List[Project]] = None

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
    candidate_status: str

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

def get_career_highlights_by_skill(primary_skill, experience):
    """Generate 20+ career highlights bullet points based on skill"""
    base_highlights = [
        f"Having total {experience}+ years of experience and around {experience} years relevant on {primary_skill}",
        "Implemented business functionality to created calculated tables, measures, and columns using different kinds of DAX functions",
        "Created Dynamic Multilingual reports with advanced visualizations",
        "Worked on different native visualizations (table, matrix, kpi, gauge, various types of charts, and maps) and custom visualizations",
        "Used different types of slicers, filters (static and dynamic), cards, KPIs, and gauges",
        "Worked with Edit Interactions and Sync slicers for interactive reporting",
        "Worked with Dataflow, live connection and SharePoint integration",
        "Implemented Extract and Transform operations extensively in data preparation",
        "Created Dynamic time-based calculations like MTD, QTD, YTD etc",
        "Created reports with drill up, drill down and drill through options",
        "Worked on creating different types of relationships between two or more tables in the data model",
        "Created Bookmarks for easy navigation between report pages",
        "Installed and configured Enterprise gateway and Personal gateway",
        "Experience in sharing reports and created alerts for automated notifications",
        "Having good experience in maintaining documentation for all mapping related data",
        "Creating automated workflows to optimize business processes and reduce manual effort",
        "Adept at identifying opportunities to automate repetitive tasks and streamline operations",
        "Experience in Data Gateway for data refreshing and scheduling",
        "Published Reports and Dashboards and made them available in Service to clients and mobile apps",
        "Good at database concepts (joins, sub queries, views, and procedures)",
        "A self-motivated, quick learner and reliable team player with a set of strong technical skills"
    ]
    return base_highlights

def get_project_responsibilities_by_role(project_num, primary_skill):
    """Generate project-specific responsibilities (15+ bullets for Project 1, 12+ for Project 2)"""
    
    if project_num == 1:
        # Project 1: 15+ responsibilities
        return [
            f"Worked on various {primary_skill} Visuals and Visual Properties including Pie Chart, Funnel, Scatter Bar Chart and Column Charts etc",
            "Worked with Line Charts, Gantt Charts for Customized Visualizations",
            "Having experience on Divergent Properties, Conditional Formatting, Column Formatting and Table Bars",
            "Worked with Column (Field) Grouping, Hierarchies Creations and Usage",
            "Worked on Drill-Ups, Drilldowns, Expand Fields to next level and Expand All Levels",
            "Working with various Visualizations for Maps and Interactive Visuals including Slicers and Visual Sync",
            "Working with Field Properties, Modelling Options and Formatting Options for Comparative Reporting",
            "Working with Desktop Options, Settings and Show Data / See Records Options",
            "Experience with Cloud Configurations and Workspace Creations & Settings",
            "Working with Report Publish options from Desktop to Service",
            "Creating Dashboards with Tiles and Pins from Reports, Insights and Workbooks",
            "Implement DAX Measures and Calculations for various Business Aggregations",
            "Sharing Reports, Dashboards, Organizational Content Packs and App Workspace",
            "Developed custom report tool tips for different reports to showcase multiple data points",
            "Created Partitions, Actions, Aggregations and KPIs for performance optimization"
        ]
    else:
        # Project 2: 12+ responsibilities
        return [
            "Extracting data from different kind of source systems and cleansing by applying business rules",
            "Building the relationships between the various dimension and fact tables",
            f"Creating calculated measures and columns with {primary_skill} functions",
            "Created Partitions, Actions, Aggregations and KPI's",
            "Developed custom report tool tips for different reports to showcase the multiple data points in one report",
            "Used Table, Matrix, Bar, Card, Gauge, Slicers and Line charts visualizations",
            "Worked on On-Premises Gateway to refresh the data sources/creating a live connection",
            "Developed packages for the conversion of different source systems to target database",
            "Creating Database objects - tables, views, functions and developing procedures",
            "Responsible for building the reports and deploy into Service",
            "Responsible for building dashboards in Service for end users",
            "Published reports and schedule the data sets for automatic refresh",
            "Sharing the Dashboards to end users with appropriate permissions"
        ]

def generate_comprehensive_projects_old(primary_skill, secondary_skills):
    """OLD VERSION - Generate 3-4 detailed projects with 4-5 bullet points each"""
    projects = []
    
    # Project 1: Primary skill project (5 bullet points)
    project1_bullets = {
        "Java": [
            "Developed enterprise-grade microservices architecture using Spring Boot 2.7+ and Java 11+, implementing RESTful APIs with JWT authentication and role-based access control",
            "Designed and implemented scalable backend services with PostgreSQL/Oracle databases, optimizing complex queries resulting in 40% performance improvement",
            "Integrated messaging systems using Apache Kafka for asynchronous processing, handling 10K+ messages/second with fault tolerance and retry mechanisms",
            "Implemented comprehensive unit and integration testing using JUnit, Mockito, and TestContainers achieving 85%+ code coverage",
            "Deployed applications on AWS EC2/ECS using Docker containers, configured CI/CD pipelines with Jenkins for automated deployments"
        ],
        "Python": [
            "Built scalable backend services using Python 3.9+ with Django/Flask/FastAPI frameworks, implementing REST APIs with SQLAlchemy ORM and PostgreSQL integration",
            "Developed data processing pipelines using Pandas and NumPy, processing 1M+ records daily with optimized ETL workflows",
            "Integrated Redis caching layer reducing database load by 60% and improving API response times from 500ms to 80ms",
            "Implemented Celery for asynchronous task processing with RabbitMQ message broker, handling background jobs efficiently",
            "Deployed applications on AWS Lambda and EC2 with auto-scaling groups, configured CloudWatch monitoring and alerting"
        ],
        "React": [
            "Developed modern, responsive single-page applications using React.js 18+ with Redux Toolkit for centralized state management",
            "Implemented complex UI components with React Hooks (useState, useEffect, useContext, useReducer) and custom hooks for reusable logic",
            "Integrated RESTful APIs using Axios with interceptors for authentication, error handling, and request/response transformation",
            "Optimized application performance through code splitting, lazy loading, and React.memo resulting in 50% faster page loads",
            "Implemented comprehensive testing using Jest and React Testing Library achieving 80%+ test coverage"
        ],
        "Node.js": [
            "Developed high-performance backend services using Node.js 18+ and Express.js, implementing RESTful and GraphQL APIs",
            "Integrated MongoDB/PostgreSQL databases using Mongoose/Sequelize ORM with optimized indexing strategies",
            "Implemented Redis caching and session management, reducing API response time by 65%",
            "Built real-time features using Socket.io for bi-directional communication handling 5K+ concurrent connections",
            "Deployed microservices on AWS ECS/EKS with Docker containers, configured load balancers and auto-scaling policies"
        ],
        "AWS": [
            "Architected and deployed cloud-native applications on AWS using services including EC2, S3, Lambda, RDS, DynamoDB, and CloudFront",
            "Implemented Infrastructure as Code using Terraform and CloudFormation, managing multi-environment deployments with version control",
            "Configured auto-scaling groups, load balancers (ALB/NLB), and CloudWatch monitoring with custom metrics and alarms",
            "Established CI/CD pipelines using CodePipeline, CodeBuild, and CodeDeploy for automated testing and deployments",
            "Implemented security best practices including IAM policies, Security Groups, VPC configurations, and encryption at rest/in transit"
        ]
    }
    
    bullets = project1_bullets.get(primary_skill, project1_bullets["Java"])
    projects.append({
        "title": f"{primary_skill} Full-Stack Development",
        "bullets": bullets
    })
    
    # Add 2-3 more projects from secondary skills
    secondary_templates = {
        "Python": [
            "Designed and implemented data processing pipelines using Python, Pandas, and Apache Airflow for ETL workflows",
            "Built REST APIs with FastAPI achieving <100ms response times, integrated with PostgreSQL and Redis",
            "Implemented automated testing with pytest and pytest-cov achieving 90%+ code coverage",
            "Deployed applications using Docker containers on AWS EC2 with CI/CD automation"
        ],
        "React": [
            "Developed responsive web applications using React.js, Material-UI, and Tailwind CSS",
            "Implemented state management using Redux/Context API with proper action-reducer patterns",
            "Integrated third-party APIs and payment gateways (Stripe, PayPal) with error handling",
            "Optimized bundle size through code splitting and lazy loading, improving performance scores"
        ],
        "AWS": [
            "Deployed scalable applications on AWS using EC2, S3, RDS, Lambda, and API Gateway",
            "Configured VPC networking, security groups, and IAM policies following least privilege principle",
            "Implemented monitoring and alerting using CloudWatch and SNS for proactive incident management",
            "Managed infrastructure using Terraform IaC with state management and version control"
        ],
        "Docker": [
            "Containerized applications using Docker with multi-stage builds for optimized image sizes",
            "Orchestrated containers using Docker Compose for local development and testing",
            "Implemented container security scanning and vulnerability assessments",
            "Configured Docker networking and volumes for persistent data management"
        ],
        "MongoDB": [
            "Designed NoSQL database schemas for MongoDB with proper indexing strategies",
            "Implemented aggregation pipelines for complex data queries and analytics",
            "Managed replica sets and sharding for high availability and horizontal scaling",
            "Optimized query performance through indexing and query pattern analysis"
        ],
        "DevOps": [
            "Implemented end-to-end CI/CD pipelines using Jenkins/GitLab CI for automated deployments",
            "Configured Kubernetes clusters for container orchestration with Helm charts",
            "Established monitoring stack using Prometheus, Grafana, and ELK for observability",
            "Automated infrastructure provisioning using Ansible and Terraform"
        ]
    }
    
    for i, skill in enumerate(secondary_skills[:2], 2):
        if skill in secondary_templates:
            projects.append({
                "title": f"{skill} Implementation & Integration",
                "bullets": secondary_templates[skill]
            })
    
    return projects

def add_heading(doc, text, level=1, color=None):
    heading = doc.add_heading(level=level)
    run = heading.add_run(text)
    run.bold = True
    run.font.size = Pt(14 if level == 2 else 16)
    run.font.name = 'Arial'
    if color:
        run.font.color.rgb = RGBColor(*color)
    heading.paragraph_format.space_before = Pt(12)
    heading.paragraph_format.space_after = Pt(6)
    return heading

def add_paragraph_with_format(doc, text, bold=False, font_size=11, space_after=6, color=None):
    para = doc.add_paragraph()
    run = para.add_run(text)
    run.font.name = 'Arial'
    run.font.size = Pt(font_size)
    run.bold = bold
    if color:
        run.font.color.rgb = RGBColor(*color)
    para.paragraph_format.space_after = Pt(space_after)
    para.paragraph_format.line_spacing = 1.15
    return para

def generate_resume_docx(profile_data: dict) -> bytes:
    """Generate resume using actual candidate data"""
    doc = Document()
    
    sections = doc.sections
    for section in sections:
        section.top_margin = Inches(0.5)
        section.bottom_margin = Inches(0.5)
        section.left_margin = Inches(0.75)
        section.right_margin = Inches(0.75)
    
    # HEADER: Name
    name_para = doc.add_paragraph()
    name_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    name_run = name_para.add_run(profile_data['full_name'].upper())
    name_run.bold = True
    name_run.font.size = Pt(16)
    name_run.font.name = 'Arial'
    name_para.paragraph_format.space_after = Pt(2)
    
    # HEADER: Title
    title_para = doc.add_paragraph()
    title_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    title_run = title_para.add_run(f"{profile_data['primary_skill']} Developer")
    title_run.font.size = Pt(12)
    title_run.font.name = 'Arial'
    title_para.paragraph_format.space_after = Pt(6)
    
    # HEADER: Contact Info
    contact_para = doc.add_paragraph()
    contact_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    contact_text = f"Email: {profile_data['email']}                                                                                           Mobile:  {profile_data['phone_number']}"
    contact_run = contact_para.add_run(contact_text)
    contact_run.font.size = Pt(10)
    contact_run.font.name = 'Arial'
    contact_para.paragraph_format.space_after = Pt(12)
    
    # SECTION 1: CAREER OBJECTIVE
    obj_heading = doc.add_paragraph()
    obj_heading_run = obj_heading.add_run('CAREER OBJECTIVE:')
    obj_heading_run.bold = True
    obj_heading_run.font.size = Pt(11)
    obj_heading_run.font.name = 'Arial'
    obj_heading.paragraph_format.space_after = Pt(6)
    
    obj_para = doc.add_paragraph()
    obj_text = f"To pursue my career in an organization, which caters to my core competencies in {profile_data['primary_skill']} and related technologies, where I can instigate my skills, knowledge & experience to achieve organizational goals through continuous learning & self-development, while being innovative and enduring and to Lead a team and attain the goals and visions set by organization."
    obj_run = obj_para.add_run(obj_text)
    obj_run.font.size = Pt(10)
    obj_run.font.name = 'Arial'
    obj_para.paragraph_format.space_after = Pt(12)
    obj_para.paragraph_format.line_spacing = 1.15
    
    # SECTION 2: CAREER HIGHLIGHTS
    ch_heading = doc.add_paragraph()
    ch_heading_run = ch_heading.add_run('CAREER HIGHLIGHTS:')
    ch_heading_run.bold = True
    ch_heading_run.font.size = Pt(11)
    ch_heading_run.font.name = 'Arial'
    ch_heading.paragraph_format.space_after = Pt(6)
    
    highlights = get_career_highlights_by_skill(profile_data['primary_skill'], profile_data['total_experience'])
    for highlight in highlights:
        para = doc.add_paragraph(highlight, style='List Bullet')
        para.paragraph_format.left_indent = Inches(0.25)
        para.paragraph_format.space_after = Pt(2)
        for run in para.runs:
            run.font.name = 'Arial'
            run.font.size = Pt(10)
    
    doc.add_paragraph()
    
    # SECTION 3: ACADEMIC PROFILE
    ac_heading = doc.add_paragraph()
    ac_heading_run = ac_heading.add_run('ACADEMIC PROFILE:')
    ac_heading_run.bold = True
    ac_heading_run.font.size = Pt(11)
    ac_heading_run.font.name = 'Arial'
    ac_heading.paragraph_format.space_after = Pt(6)
    
    # Use actual education data
    education_list = profile_data.get('education', [])
    if education_list:
        for edu in education_list:
            edu_text = f"{edu.get('department', 'Computer Science Engineering')} from {edu.get('college', 'Engineering College')}, Affiliated to {edu.get('university', 'University')} ({edu.get('start_year', '')}-{edu.get('passout_year', '')}) with CGPA of {edu.get('cgpa', '0')}."
            ac_para = doc.add_paragraph(edu_text, style='List Bullet')
            ac_para.paragraph_format.left_indent = Inches(0.25)
            for run in ac_para.runs:
                run.font.name = 'Arial'
                run.font.size = Pt(10)
    else:
        ac_para = doc.add_paragraph('B.Tech in Computer Science Engineering from Reputed Engineering College with good CGPA.', style='List Bullet')
        ac_para.paragraph_format.left_indent = Inches(0.25)
        for run in ac_para.runs:
            run.font.name = 'Arial'
            run.font.size = Pt(10)
    
    doc.add_paragraph()
    
    # SECTION 4: TECHNICAL SKILLS
    ts_heading = doc.add_paragraph()
    ts_heading_run = ts_heading.add_run('TECHNICAL SKILLS:')
    ts_heading_run.bold = True
    ts_heading_run.font.size = Pt(11)
    ts_heading_run.font.name = 'Arial'
    ts_heading.paragraph_format.space_after = Pt(6)
    
    # Use actual technical skills data
    tech_skills = profile_data.get('technical_skills', {})
    skills_data = [
        ('OPERATING SYSTEM', tech_skills.get('operating_system', 'WINDOWS FAMILY')),
        ('RDBMS', tech_skills.get('rdbms', ', '.join(profile_data.get('secondary_skills', [])[:4]))),
        ('ETL TOOLS', tech_skills.get('etl_tools', 'Query Editor, Data Modeling, ETL Pipelines')),
        ('REPORTING TOOLS', tech_skills.get('reporting_tools', f"{profile_data['primary_skill']} Desktop, Service")),
        ('QUERY LANGUAGE', tech_skills.get('query_language', 'SQL, DAX, Python'))
    ]
    
    for skill_cat, skill_val in skills_data:
        if skill_val:
            skill_para = doc.add_paragraph()
            skill_para.paragraph_format.left_indent = Inches(0.5)
            skill_para.paragraph_format.space_after = Pt(3)
            
            cat_run = skill_para.add_run(f"{skill_cat}".ljust(40))
            cat_run.font.name = 'Arial'
            cat_run.font.size = Pt(10)
            
            sep_run = skill_para.add_run(':    ')
            sep_run.font.name = 'Arial'
            sep_run.font.size = Pt(10)
            
            val_run = skill_para.add_run(skill_val)
            val_run.font.name = 'Arial'
            val_run.font.size = Pt(10)
    
    doc.add_paragraph()
    
    # SECTION 5: PROFESSIONAL EXPERIENCE
    pe_heading = doc.add_paragraph()
    pe_heading_run = pe_heading.add_run('PROFESSIONAL EXPERIENCE:')
    pe_heading_run.bold = True
    pe_heading_run.font.size = Pt(11)
    pe_heading_run.font.name = 'Arial'
    pe_heading.paragraph_format.space_after = Pt(6)
    
    # Use actual work experience data
    work_exp_list = profile_data.get('work_experience', [])
    if work_exp_list:
        for work in work_exp_list:
            exp_text = f"Working as {work.get('designation', 'Software Developer')} in {work.get('company', 'IT Company')}, from {work.get('from_date', 'Date')} to {work.get('to_date', 'Present')}"
            exp_para = doc.add_paragraph(exp_text, style='List Bullet')
            exp_para.paragraph_format.left_indent = Inches(0.25)
            for run in exp_para.runs:
                run.font.name = 'Arial'
                run.font.size = Pt(10)
    else:
        exp_para1 = doc.add_paragraph(f'Working as Software Developer in Leading IT Company, {profile_data["preferred_location"]} from Present to till date', style='List Bullet')
        exp_para1.paragraph_format.left_indent = Inches(0.25)
        for run in exp_para1.runs:
            run.font.name = 'Arial'
            run.font.size = Pt(10)
    
    doc.add_paragraph()
    
    # PROJECTS: Use actual project data
    projects_list = profile_data.get('projects', [])
    if projects_list:
        for idx, project in enumerate(projects_list, 1):
            proj_heading = doc.add_paragraph()
            proj_heading_run = proj_heading.add_run(f'PROJECT {"#" if idx > 1 else ""}{idx}:')
            proj_heading_run.bold = True
            proj_heading_run.font.size = Pt(11)
            proj_heading_run.font.name = 'Arial'
            proj_heading.paragraph_format.space_after = Pt(4)
            
            proj_details = [
                ('Project Title', project.get('title', 'Project Name')),
                ('Role', project.get('role', f'{profile_data["primary_skill"]} Developer')),
                ('Environment', project.get('environment', f'{profile_data["primary_skill"]}, SQL Server'))
            ]
            
            for label, value in proj_details:
                detail_para = doc.add_paragraph(style='List Bullet')
                detail_para.paragraph_format.left_indent = Inches(0.25)
                detail_para.paragraph_format.space_after = Pt(2)
                
                label_run = detail_para.add_run(f'{label}\t: ')
                label_run.font.name = 'Arial'
                label_run.font.size = Pt(10)
                label_run.bold = True
                
                value_run = detail_para.add_run(value)
                value_run.font.name = 'Arial'
                value_run.font.size = Pt(10)
            
            resp_para = doc.add_paragraph()
            resp_run = resp_para.add_run('Responsibilities:')
            resp_run.bold = True
            resp_run.font.size = Pt(10)
            resp_run.font.name = 'Arial'
            resp_para.paragraph_format.space_after = Pt(4)
            
            responsibilities = project.get('responsibilities', [])
            for resp in responsibilities:
                resp_bullet = doc.add_paragraph(resp, style='List Bullet')
                resp_bullet.paragraph_format.left_indent = Inches(0.25)
                resp_bullet.paragraph_format.space_after = Pt(2)
                for run in resp_bullet.runs:
                    run.font.name = 'Arial'
                    run.font.size = Pt(10)
            
            doc.add_paragraph()
    else:
        # Use template projects if no actual data
        proj1_heading = doc.add_paragraph()
        proj1_heading_run = proj1_heading.add_run('PROJECT 1:')
        proj1_heading_run.bold = True
        proj1_heading_run.font.size = Pt(11)
        proj1_heading_run.font.name = 'Arial'
        proj1_heading.paragraph_format.space_after = Pt(4)
        
        proj1_responsibilities = get_project_responsibilities_by_role(1, profile_data['primary_skill'])
        for resp in proj1_responsibilities[:10]:
            resp_bullet = doc.add_paragraph(resp, style='List Bullet')
            resp_bullet.paragraph_format.left_indent = Inches(0.25)
            resp_bullet.paragraph_format.space_after = Pt(2)
            for run in resp_bullet.runs:
                run.font.name = 'Arial'
                run.font.size = Pt(10)
    
    buffer = io.BytesIO()
    doc.save(buffer)
    buffer.seek(0)
    return buffer.getvalue()
    """Generate resume in EXACT format matching Indraja template"""
    doc = Document()
    
    sections = doc.sections
    for section in sections:
        section.top_margin = Inches(0.5)
        section.bottom_margin = Inches(0.5)
        section.left_margin = Inches(0.75)
        section.right_margin = Inches(0.75)
    
    # HEADER: Name
    name_para = doc.add_paragraph()
    name_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    name_run = name_para.add_run(profile_data['full_name'].upper())
    name_run.bold = True
    name_run.font.size = Pt(16)
    name_run.font.name = 'Arial'
    name_para.paragraph_format.space_after = Pt(2)
    
    # HEADER: Title
    title_para = doc.add_paragraph()
    title_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    title_run = title_para.add_run(f"{profile_data['primary_skill']} Developer")
    title_run.font.size = Pt(12)
    title_run.font.name = 'Arial'
    title_para.paragraph_format.space_after = Pt(6)
    
    # HEADER: Contact Info
    contact_para = doc.add_paragraph()
    contact_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    contact_text = f"Email: {profile_data['email']}                                                                                           Mobile:  {profile_data['phone_number']}"
    contact_run = contact_para.add_run(contact_text)
    contact_run.font.size = Pt(10)
    contact_run.font.name = 'Arial'
    contact_para.paragraph_format.space_after = Pt(12)
    
    # SECTION 1: CAREER OBJECTIVE
    obj_heading = doc.add_paragraph()
    obj_heading_run = obj_heading.add_run('CAREER OBJECTIVE:')
    obj_heading_run.bold = True
    obj_heading_run.font.size = Pt(11)
    obj_heading_run.font.name = 'Arial'
    obj_heading.paragraph_format.space_after = Pt(6)
    
    obj_para = doc.add_paragraph()
    obj_text = f"To pursue my career in an organization, which caters to my core competencies in {profile_data['primary_skill']} and related technologies, where I can instigate my skills, knowledge & experience to achieve organizational goals through continuous learning & self-development, while being innovative and enduring and to Lead a team and attain the goals and visions set by organization."
    obj_run = obj_para.add_run(obj_text)
    obj_run.font.size = Pt(10)
    obj_run.font.name = 'Arial'
    obj_para.paragraph_format.space_after = Pt(12)
    obj_para.paragraph_format.line_spacing = 1.15
    
    # SECTION 2: CAREER HIGHLIGHTS
    ch_heading = doc.add_paragraph()
    ch_heading_run = ch_heading.add_run('CAREER HIGHLIGHTS:')
    ch_heading_run.bold = True
    ch_heading_run.font.size = Pt(11)
    ch_heading_run.font.name = 'Arial'
    ch_heading.paragraph_format.space_after = Pt(6)
    
    highlights = get_career_highlights_by_skill(profile_data['primary_skill'], profile_data['total_experience'])
    for highlight in highlights:
        para = doc.add_paragraph(highlight, style='List Bullet')
        para.paragraph_format.left_indent = Inches(0.25)
        para.paragraph_format.space_after = Pt(2)
        for run in para.runs:
            run.font.name = 'Arial'
            run.font.size = Pt(10)
    
    doc.add_paragraph()
    
    # SECTION 3: ACADEMIC PROFILE
    ac_heading = doc.add_paragraph()
    ac_heading_run = ac_heading.add_run('ACADEMIC PROFILE:')
    ac_heading_run.bold = True
    ac_heading_run.font.size = Pt(11)
    ac_heading_run.font.name = 'Arial'
    ac_heading.paragraph_format.space_after = Pt(6)
    
    ac_para = doc.add_paragraph('B.Tech in Computer Science Engineering from Reputed Engineering College, Affiliated to University with CGPA of 7.5+.', style='List Bullet')
    ac_para.paragraph_format.left_indent = Inches(0.25)
    for run in ac_para.runs:
        run.font.name = 'Arial'
        run.font.size = Pt(10)
    
    doc.add_paragraph()
    
    # SECTION 4: TECHNICAL SKILLS
    ts_heading = doc.add_paragraph()
    ts_heading_run = ts_heading.add_run('TECHNICAL SKILLS:')
    ts_heading_run.bold = True
    ts_heading_run.font.size = Pt(11)
    ts_heading_run.font.name = 'Arial'
    ts_heading.paragraph_format.space_after = Pt(6)
    
    # Technical skills in tabular format
    skills_data = [
        ('OPERATING SYSTEM', 'WINDOWS FAMILY'),
        ('RDBMS', ', '.join(profile_data['secondary_skills'][:4])),
        ('ETL TOOLS', 'Query Editor, Data Modeling, ETL Pipelines'),
        ('REPORTING TOOLS', f"{profile_data['primary_skill']} Desktop, Service, Power Apps"),
        ('QUERY LANGUAGE', 'SQL, DAX, Python')
    ]
    
    for skill_cat, skill_val in skills_data:
        skill_para = doc.add_paragraph()
        skill_para.paragraph_format.left_indent = Inches(0.5)
        skill_para.paragraph_format.space_after = Pt(3)
        
        cat_run = skill_para.add_run(f"{skill_cat}".ljust(40))
        cat_run.font.name = 'Arial'
        cat_run.font.size = Pt(10)
        cat_run.bold = False
        
        sep_run = skill_para.add_run(':    ')
        sep_run.font.name = 'Arial'
        sep_run.font.size = Pt(10)
        
        val_run = skill_para.add_run(skill_val)
        val_run.font.name = 'Arial'
        val_run.font.size = Pt(10)
    
    doc.add_paragraph()
    
    # SECTION 5: PROFESSIONAL EXPERIENCE
    pe_heading = doc.add_paragraph()
    pe_heading_run = pe_heading.add_run('PROFESSIONAL EXPERIENCE:')
    pe_heading_run.bold = True
    pe_heading_run.font.size = Pt(11)
    pe_heading_run.font.name = 'Arial'
    pe_heading.paragraph_format.space_after = Pt(6)
    
    exp_para1 = doc.add_paragraph(f'Working as Software Developer in Leading IT Company, {profile_data["preferred_location"]} from Present to till date', style='List Bullet')
    exp_para1.paragraph_format.left_indent = Inches(0.25)
    for run in exp_para1.runs:
        run.font.name = 'Arial'
        run.font.size = Pt(10)
    
    years_ago = int(profile_data['total_experience'])
    exp_para2 = doc.add_paragraph(f'Worked as Graduate Engineer trainee in Software Company, India from {years_ago} years ago to Present', style='List Bullet')
    exp_para2.paragraph_format.left_indent = Inches(0.25)
    for run in exp_para2.runs:
        run.font.name = 'Arial'
        run.font.size = Pt(10)
    
    doc.add_paragraph()
    
    # PROJECT 1
    proj1_heading = doc.add_paragraph()
    proj1_heading_run = proj1_heading.add_run('PROJECT 1:')
    proj1_heading_run.bold = True
    proj1_heading_run.font.size = Pt(11)
    proj1_heading_run.font.name = 'Arial'
    proj1_heading.paragraph_format.space_after = Pt(4)
    
    proj1_details = [
        ('Project Title', f'{profile_data["primary_skill"]} Performance Monitoring and Optimization Dashboard'),
        ('Role', f'{profile_data["primary_skill"]} Developer'),
        ('Environment', f'{profile_data["primary_skill"]}, SQL Server, Excel, SharePoint')
    ]
    
    for label, value in proj1_details:
        detail_para = doc.add_paragraph(style='List Bullet')
        detail_para.paragraph_format.left_indent = Inches(0.25)
        detail_para.paragraph_format.space_after = Pt(2)
        
        label_run = detail_para.add_run(f'{label}\t: ')
        label_run.font.name = 'Arial'
        label_run.font.size = Pt(10)
        label_run.bold = True
        
        value_run = detail_para.add_run(value)
        value_run.font.name = 'Arial'
        value_run.font.size = Pt(10)
    
    resp_para = doc.add_paragraph()
    resp_run = resp_para.add_run('Responsibilities:')
    resp_run.bold = True
    resp_run.font.size = Pt(10)
    resp_run.font.name = 'Arial'
    resp_para.paragraph_format.space_after = Pt(4)
    
    proj1_responsibilities = get_project_responsibilities_by_role(1, profile_data['primary_skill'])
    for resp in proj1_responsibilities:
        resp_bullet = doc.add_paragraph(resp, style='List Bullet')
        resp_bullet.paragraph_format.left_indent = Inches(0.25)
        resp_bullet.paragraph_format.space_after = Pt(2)
        for run in resp_bullet.runs:
            run.font.name = 'Arial'
            run.font.size = Pt(10)
    
    doc.add_paragraph()
    
    # PROJECT 2
    proj2_heading = doc.add_paragraph()
    proj2_heading_run = proj2_heading.add_run('PROJECT #2:')
    proj2_heading_run.bold = True
    proj2_heading_run.font.size = Pt(11)
    proj2_heading_run.font.name = 'Arial'
    proj2_heading.paragraph_format.space_after = Pt(4)
    
    secondary_skill = profile_data['secondary_skills'][0] if profile_data['secondary_skills'] else profile_data['primary_skill']
    proj2_details = [
        ('Project Title', f'Enterprise {secondary_skill} Supply Chain & Inventory Dashboard'),
        ('Role', f'{profile_data["primary_skill"]} Developer'),
        ('Environment', f'{profile_data["primary_skill"]}, SQL Server, SharePoint, Excel')
    ]
    
    for label, value in proj2_details:
        detail_para = doc.add_paragraph(style='List Bullet')
        detail_para.paragraph_format.left_indent = Inches(0.25)
        detail_para.paragraph_format.space_after = Pt(2)
        
        label_run = detail_para.add_run(f'{label}\t: ')
        label_run.font.name = 'Arial'
        label_run.font.size = Pt(10)
        label_run.bold = True
        
        value_run = detail_para.add_run(value)
        value_run.font.name = 'Arial'
        value_run.font.size = Pt(10)
    
    resp2_para = doc.add_paragraph()
    resp2_run = resp2_para.add_run('Responsibilities:')
    resp2_run.bold = True
    resp2_run.font.size = Pt(10)
    resp2_run.font.name = 'Arial'
    resp2_para.paragraph_format.space_after = Pt(4)
    
    proj2_responsibilities = get_project_responsibilities_by_role(2, profile_data['primary_skill'])
    for resp in proj2_responsibilities:
        resp_bullet = doc.add_paragraph(resp, style='List Bullet')

@api_router.delete("/admin/candidate/{user_id}")
async def delete_candidate(user_id: str, current_user: dict = Depends(get_current_user)):
    """Admin endpoint to delete a candidate"""
    if current_user["type"] != "admin":
        raise HTTPException(status_code=403, detail="Access denied")
    
    # Delete from profiles
    profile_result = await db.profiles.delete_one({"user_id": user_id})
    # Delete from users
    user_result = await db.users.delete_one({"user_id": user_id})
    # Delete resumes
    await db.resumes.delete_many({"user_id": user_id})
    
    if profile_result.deleted_count == 0 and user_result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Candidate not found")
    
    return {"message": "Candidate deleted successfully", "user_id": user_id}

@api_router.post("/admin/candidate/{user_id}/generate-resume")
async def admin_generate_resume(user_id: str, current_user: dict = Depends(get_current_user)):
    """Admin endpoint to generate resume for a candidate"""
    if current_user["type"] != "admin":
        raise HTTPException(status_code=403, detail="Access denied")
    
    profile = await db.profiles.find_one({"user_id": user_id}, {"_id": 0})
    if not profile:
        raise HTTPException(status_code=404, detail="Candidate not found")
    
    if not profile.get("primary_skill"):
        raise HTTPException(status_code=400, detail="Candidate profile incomplete - primary skill required")
    
    resume_id = str(uuid.uuid4())
    docx_data = generate_resume_docx(profile)
    
    resume_doc = {
        "resume_id": resume_id,
        "user_id": user_id,
        "docx_data": docx_data,
        "generated_at": datetime.now(timezone.utc).isoformat()
    }
    await db.resumes.insert_one(resume_doc)
    
    await db.profiles.update_one(
        {"user_id": user_id},
        {"$set": {"has_resume": True, "resume_id": resume_id}}
    )
    
    return {"message": "Resume generated successfully", "resume_id": resume_id}

@api_router.get("/")
async def root():
    return {"message": "TechNext Candidate Automation Portal API"}

@app.get("/health")
async def health_check():
    """Health check endpoint for Kubernetes liveness/readiness probes"""
    return {"status": "healthy", "service": "TechNext Portal"}

@app.get("/")
async def app_root():
    return {"message": "TechNext Candidate Automation Portal", "status": "running"}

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
        "resume_id": None,
        "candidate_status": "Active",
        "education": [],
        "work_experience": [],
        "technical_skills": {
            "operating_system": "WINDOWS FAMILY",
            "rdbms": "",
            "etl_tools": "",
            "reporting_tools": "",
            "query_language": ""
        },
        "projects": []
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
    docx_data = generate_resume_docx(profile)
    
    resume_doc = {
        "resume_id": resume_id,
        "user_id": current_user["sub"],
        "docx_data": docx_data,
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
    filename = f"{profile['full_name'].replace(' ', '_')}_Resume.docx"
    
    return StreamingResponse(
        io.BytesIO(resume["docx_data"]),
        media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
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
        # Only calculate Naukri status for Active candidates
        candidate_status = candidate.get("candidate_status", "Active")
        if candidate_status == "Active":
            status = get_naukri_status(candidate.get("naukri_last_updated"))
        else:
            status = "inactive"
        
        result.append(CandidateRow(
            user_id=candidate["user_id"],
            full_name=candidate["full_name"],
            email=candidate["email"],
            primary_skill=candidate.get("primary_skill", "N/A"),
            total_experience=candidate.get("total_experience", 0.0),
            naukri_last_updated=candidate.get("naukri_last_updated"),
            status=status,
            has_resume=candidate.get("has_resume", False),
            resume_id=candidate.get("resume_id"),
            candidate_status=candidate_status
        ))
    
    return result

@api_router.put("/admin/candidate/{user_id}/status")
async def update_candidate_status(user_id: str, candidate_status: str, current_user: dict = Depends(get_current_user)):
    if current_user["type"] != "admin":
        raise HTTPException(status_code=403, detail="Access denied")
    
    if candidate_status not in ["Active", "Dropped", "Offer Letter Received"]:
        raise HTTPException(status_code=400, detail="Invalid status")
    
    result = await db.profiles.update_one(
        {"user_id": user_id},
        {"$set": {"candidate_status": candidate_status}}
    )
    
    if result.modified_count == 0:
        raise HTTPException(status_code=404, detail="Candidate not found")
    
    return {"message": "Candidate status updated successfully", "status": candidate_status}


async def send_naukri_reminder_email(candidate_email: str, candidate_name: str):
    """Send Naukri profile update reminder email"""
    if not RESEND_API_KEY:
        logger.warning("RESEND_API_KEY not configured, skipping email")
        return False
    
    html_content = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <style>
            body {{ font-family: Arial, sans-serif; line-height: 1.6; color: #333; }}
            .container {{ max-width: 600px; margin: 0 auto; padding: 20px; }}
            .header {{ background: linear-gradient(135deg, #0056D2 0%, #003380 100%); color: white; padding: 30px; text-align: center; border-radius: 8px 8px 0 0; }}
            .content {{ background: #f8f9fa; padding: 30px; border-radius: 0 0 8px 8px; }}
            .button {{ background: #0056D2; color: white; padding: 12px 30px; text-decoration: none; border-radius: 6px; display: inline-block; margin: 20px 0; }}
            .footer {{ text-align: center; margin-top: 20px; font-size: 12px; color: #666; }}
        </style>
    </head>
    <body>
        <div class="container">
            <div class="header">
                <h1>TechNext Reminder</h1>
            </div>
            <div class="content">
                <p>Hi <strong>{candidate_name}</strong>,</p>
                
                <p>This is a friendly reminder from <strong>TechNext</strong> to update your Naukri profile today.</p>
                
                <p><strong>Why is this important?</strong></p>
                <ul>
                    <li>Keeps your profile visible to recruiters</li>
                    <li>Shows you're actively looking for opportunities</li>
                    <li>Helps us find better job matches for you</li>
                    <li>Improves your chances of getting shortlisted</li>
                </ul>
                
                <p>It only takes 2 minutes to update your profile!</p>
                
                <p style="margin-top: 25px;">
                    <strong>After updating, please log in to the TechNext portal and click "I have updated my Naukri profile" to track your activity.</strong>
                </p>
                
                <div style="text-align: center;">
                    <a href="https://www.naukri.com" class="button">Update Naukri Profile</a>
                </div>
                
                <p style="margin-top: 30px; font-size: 14px; color: #666;">
                    Thank you for being part of TechNext!<br>
                    <strong>- TechNext Team</strong>
                </p>
            </div>
            <div class="footer">
                <p>&copy; {datetime.now().year} TechNext. All rights reserved.</p>
                <p>TechNext Candidate Automation Portal | www.technnext.com</p>
            </div>
        </div>
    </body>
    </html>
    """
    
    try:
        params = {
            "from": SENDER_EMAIL,
            "to": [candidate_email],
            "subject": "⏰ Reminder: Update Your Naukri Profile Today - TechNext",
            "html": html_content
        }
        
        email = await asyncio.to_thread(resend.Emails.send, params)
        logger.info(f"Reminder email sent to {candidate_email}: {email.get('id')}")
        return True
    except Exception as e:
        logger.error(f"Failed to send reminder email to {candidate_email}: {str(e)}")
        return False

async def send_daily_reminders():
    """Send daily reminders to all Active candidates who need to update their Naukri profile"""
    try:
        logger.info("Starting daily Naukri reminder job...")
        
        # Get all Active candidates who haven't updated in 7+ days or never updated
        seven_days_ago = (datetime.now(timezone.utc) - timedelta(days=7)).isoformat()
        
        candidates = await db.profiles.find({
            "candidate_status": "Active",
            "$or": [
                {"naukri_last_updated": {"$lt": seven_days_ago}},
                {"naukri_last_updated": None}
            ]
        }, {"_id": 0}).to_list(1000)
        
        sent_count = 0
        for candidate in candidates:
            if candidate.get("email"):
                success = await send_naukri_reminder_email(
                    candidate["email"],
                    candidate["full_name"]
                )
                if success:
                    sent_count += 1
                # Small delay to avoid rate limiting
                await asyncio.sleep(1)
        
        logger.info(f"Daily reminder job completed. Sent {sent_count} emails to {len(candidates)} candidates.")
    except Exception as e:
        logger.error(f"Error in daily reminder job: {str(e)}")

# Initialize scheduler
scheduler = AsyncIOScheduler()
ist = pytz.timezone('Asia/Kolkata')

# Schedule daily reminders at 8:15 AM IST
scheduler.add_job(
    send_daily_reminders,
    CronTrigger(hour=8, minute=15, timezone=ist),
    id='daily_naukri_reminder',
    name='Send daily Naukri profile update reminders',
    replace_existing=True
)

@api_router.post("/admin/send-test-reminder")
async def send_test_reminder(email: EmailStr, name: str, current_user: dict = Depends(get_current_user)):
    """Admin endpoint to send a test reminder email"""
    if current_user["type"] != "admin":
        raise HTTPException(status_code=403, detail="Access denied")
    
    success = await send_naukri_reminder_email(email, name)
    if success:
        return {"message": f"Test reminder sent to {email}"}
    else:
        raise HTTPException(status_code=500, detail="Failed to send test email")

@api_router.post("/admin/trigger-daily-reminders")
async def trigger_daily_reminders(current_user: dict = Depends(get_current_user)):
    """Admin endpoint to manually trigger daily reminders"""
    if current_user["type"] != "admin":
        raise HTTPException(status_code=403, detail="Access denied")
    
    await send_daily_reminders()
    return {"message": "Daily reminders triggered successfully"}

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

@app.on_event("startup")
async def startup_event():
    """Start the scheduler on application startup"""
    scheduler.start()
    logger.info("Scheduler started - Daily reminders scheduled for 8:15 AM IST")

@app.on_event("shutdown")
async def shutdown_db_client():
    """Cleanup on shutdown"""
    scheduler.shutdown()
    client.close()
    logger.info("Application shutdown complete")