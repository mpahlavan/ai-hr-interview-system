"""Data models for candidates and interview state."""

from dataclasses import dataclass, field, asdict
from typing import Optional, Dict, List
from datetime import datetime
import json


@dataclass
class SkillScore:
    skill_name: str
    score: int  # 1-5
    evidence: str


@dataclass
class CommunicationScore:
    clarity: int  # 1-5
    conciseness: int  # 1-5
    notes: str


@dataclass
class CulturalFitScore:
    collaboration_score: int  # 1-5
    learning_mindset: int  # 1-5
    notes: str


@dataclass
class Concern:
    concern_type: str  # gap_in_knowledge, overconfidence, poor_communication, other
    description: str
    severity: str  # low, medium, high


@dataclass
class InterviewSession:
    candidate_id: str
    candidate_name: str
    job_title: str
    start_time: str = field(default_factory=lambda: datetime.now().isoformat())
    end_time: Optional[str] = None
    questions_asked: List[str] = field(default_factory=list)
    responses: List[str] = field(default_factory=list)
    skill_scores: List[SkillScore] = field(default_factory=list)
    communication_score: Optional[CommunicationScore] = None
    cultural_fit_score: Optional[CulturalFitScore] = None
    concerns: List[Concern] = field(default_factory=list)
    overall_fit_score: Optional[int] = None  # 1-5
    summary: Optional[str] = None
    recommendation: Optional[str] = None  # strong_yes, yes, maybe, no

    def to_dict(self):
        return asdict(self)

    def to_json(self) -> str:
        return json.dumps(self.to_dict(), indent=2, default=str)


@dataclass
class Candidate:
    candidate_id: str
    name: str
    email: str
    resume_path: str
    resume_content: str
    interviews: List[InterviewSession] = field(default_factory=list)

    def add_interview(self, session: InterviewSession):
        self.interviews.append(session)

    def get_latest_interview(self) -> Optional[InterviewSession]:
        return self.interviews[-1] if self.interviews else None


@dataclass
class JobDescription:
    job_title: str
    job_id: str
    required_skills: List[str]
    nice_to_have_skills: List[str]
    description: str
    key_responsibilities: List[str]

    def to_dict(self):
        return asdict(self)
