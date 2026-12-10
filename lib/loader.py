"""Utilities for loading resumes and job descriptions."""

import os
import json
from pathlib import Path
from typing import List, Dict
from .candidates import Candidate, JobDescription


class FileLoader:
    """Load candidates and job descriptions from filesystem."""

    @staticmethod
    def load_resumes(resume_dir: str) -> List[Candidate]:
        """Load all resumes from a directory."""
        candidates = []
        resume_path = Path(resume_dir)

        if not resume_path.exists():
            raise FileNotFoundError(f"Resume directory not found: {resume_dir}")

        for i, file in enumerate(resume_path.glob("*.txt")):
            content = file.read_text(encoding="utf-8")

            # Extract basic info (assume first line is name, second is email)
            lines = content.strip().split("\n")
            name = lines[0] if len(lines) > 0 else f"Candidate {i+1}"
            email = lines[1] if len(lines) > 1 else f"candidate{i+1}@example.com"

            candidate = Candidate(
                candidate_id=f"cand_{i+1:03d}",
                name=name,
                email=email,
                resume_path=str(file),
                resume_content=content
            )
            candidates.append(candidate)

        return candidates

    @staticmethod
    def load_job_description(job_file: str) -> JobDescription:
        """Load job description from JSON file."""
        job_path = Path(job_file)

        if not job_path.exists():
            raise FileNotFoundError(f"Job description file not found: {job_file}")

        with open(job_path, 'r') as f:
            job_data = json.load(f)

        return JobDescription(
            job_title=job_data.get("job_title", "Unknown Position"),
            job_id=job_data.get("job_id", "job_001"),
            required_skills=job_data.get("required_skills", []),
            nice_to_have_skills=job_data.get("nice_to_have_skills", []),
            description=job_data.get("description", ""),
            key_responsibilities=job_data.get("key_responsibilities", [])
        )

    @staticmethod
    def save_interview_results(candidate: Candidate, output_dir: str = "results"):
        """Save interview results to JSON."""
        Path(output_dir).mkdir(exist_ok=True)

        for i, interview in enumerate(candidate.interviews):
            filename = f"{output_dir}/{candidate.candidate_id}_interview_{i+1}.json"
            with open(filename, 'w') as f:
                f.write(interview.to_json())


class SampleDataGenerator:
    """Generate sample resumes and job descriptions for testing."""

    @staticmethod
    def create_sample_job_description() -> Dict:
        """Create a sample job description."""
        return {
            "job_title": "Senior Backend Engineer",
            "job_id": "job_backend_001",
            "description": "We're looking for an experienced backend engineer to build scalable APIs and services.",
            "required_skills": [
                "Python",
                "System Design",
                "Database Design",
                "API Development",
                "Testing"
            ],
            "nice_to_have_skills": [
                "Kubernetes",
                "AWS",
                "Machine Learning",
                "DevOps"
            ],
            "key_responsibilities": [
                "Design and implement scalable backend services",
                "Mentor junior engineers",
                "Participate in code reviews",
                "Contribute to system architecture decisions"
            ]
        }

    @staticmethod
    def create_sample_resumes() -> List[Dict]:
        """Create sample resumes for testing."""
        return [
            {
                "name": "Alice Johnson",
                "email": "alice@example.com",
                "content": """Alice Johnson
alice@example.com

EXPERIENCE:
- Senior Backend Engineer at TechCorp (5 years)
  - Led development of microservices architecture using Python
  - Designed and optimized database schemas for 10M+ users
  - Mentored team of 4 junior engineers

SKILLS:
- Python, Java, Go
- System Design, Database Design
- PostgreSQL, MongoDB, Redis
- API Development with FastAPI
- Unit testing, Integration testing
- AWS, Docker, Kubernetes

EDUCATION:
- BS Computer Science from State University"""
            },
            {
                "name": "Bob Smith",
                "email": "bob@example.com",
                "content": """Bob Smith
bob@example.com

EXPERIENCE:
- Backend Engineer at StartupXYZ (3 years)
  - Built REST APIs using Python and Flask
  - Implemented caching layer with Redis
  - Participated in architecture reviews

SKILLS:
- Python, JavaScript, SQL
- Flask, Django
- API Development
- MySQL, PostgreSQL
- Git, Basic DevOps

EDUCATION:
- BS Information Technology from Community College
- Self-taught in modern web development"""
            },
            {
                "name": "Carol Davis",
                "email": "carol@example.com",
                "content": """Carol Davis
carol@example.com

EXPERIENCE:
- Full Stack Developer at WebAgency (4 years)
  - Built web applications with Python backend and React frontend
  - Worked with legacy systems and modernized codebases

SKILLS:
- Python, JavaScript, HTML/CSS
- React, Django
- MySQL, MongoDB
- Basic system design knowledge
- Testing with pytest

EDUCATION:
- Self-taught developer
- Online courses in full-stack development"""
            }
        ]
