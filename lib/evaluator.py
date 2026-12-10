"""Scoring and evaluation logic for candidates."""

from typing import List, Dict
from dataclasses import dataclass
from .candidates import Candidate, InterviewSession, JobDescription
import json


@dataclass
class CandidateScore:
    candidate_id: str
    candidate_name: str
    overall_score: float
    skill_scores: Dict[str, int]
    communication_score: float
    cultural_fit_score: float
    concern_count: int
    recommendation: str
    summary: str

    def to_dict(self):
        return {
            "candidate_id": self.candidate_id,
            "candidate_name": self.candidate_name,
            "overall_score": self.overall_score,
            "skill_scores": self.skill_scores,
            "communication_score": self.communication_score,
            "cultural_fit_score": self.cultural_fit_score,
            "concern_count": self.concern_count,
            "recommendation": self.recommendation,
            "summary": self.summary
        }


class Evaluator:
    """Evaluates and scores candidates based on interview results."""

    @staticmethod
    def score_interview(session: InterviewSession, job: JobDescription) -> CandidateScore:
        """Score a completed interview session."""

        # Calculate skill scores
        skill_scores = {}
        for skill_score in session.skill_scores:
            skill_scores[skill_score.skill_name] = skill_score.score

        # Average skill score
        avg_skill = sum(skill_scores.values()) / len(skill_scores) if skill_scores else 0

        # Communication score (average of clarity and conciseness)
        comm_score = 0
        if session.communication_score:
            comm_score = (session.communication_score.clarity +
                         session.communication_score.conciseness) / 2

        # Cultural fit score (average)
        cultural_score = 0
        if session.cultural_fit_score:
            cultural_score = (session.cultural_fit_score.collaboration_score +
                            session.cultural_fit_score.learning_mindset) / 2

        # Overall score (weighted average)
        # 50% skill, 25% communication, 25% cultural fit
        overall = (avg_skill * 0.5 + comm_score * 0.25 + cultural_score * 0.25)

        # Concern penalty
        high_concern_count = sum(1 for c in session.concerns if c.severity == "high")
        overall = max(1, overall - (high_concern_count * 0.5))

        return CandidateScore(
            candidate_id=session.candidate_id,
            candidate_name=session.candidate_name,
            overall_score=round(overall, 2),
            skill_scores=skill_scores,
            communication_score=round(comm_score, 2),
            cultural_fit_score=round(cultural_score, 2),
            concern_count=len(session.concerns),
            recommendation=session.recommendation or "no",
            summary=session.summary or "No summary available"
        )

    @staticmethod
    def compare_candidates(candidates: List[Candidate], job: JobDescription) -> List[CandidateScore]:
        """Compare multiple candidates for a role."""
        scores = []

        for candidate in candidates:
            latest_interview = candidate.get_latest_interview()
            if latest_interview:
                score = Evaluator.score_interview(latest_interview, job)
                scores.append(score)

        # Sort by overall score descending
        scores.sort(key=lambda x: x.overall_score, reverse=True)
        return scores

    @staticmethod
    def generate_comparison_report(scores: List[CandidateScore]) -> str:
        """Generate a human-readable comparison report."""
        report = "=" * 80 + "\n"
        report += "CANDIDATE COMPARISON REPORT\n"
        report += "=" * 80 + "\n\n"

        for i, score in enumerate(scores, 1):
            report += f"{i}. {score.candidate_name} (ID: {score.candidate_id})\n"
            report += f"   Overall Score: {score.overall_score}/5.0\n"
            report += f"   Communication: {score.communication_score}/5.0\n"
            report += f"   Cultural Fit: {score.cultural_fit_score}/5.0\n"
            report += f"   Skills: {score.skill_scores}\n"
            report += f"   Concerns: {score.concern_count}\n"
            report += f"   Recommendation: {score.recommendation}\n"
            report += f"   Summary: {score.summary}\n"
            report += "-" * 80 + "\n"

        return report

    @staticmethod
    def skill_match_analysis(candidate_scores: List[CandidateScore],
                            job: JobDescription) -> Dict:
        """Analyze how well candidates match required skills."""
        analysis = {
            "job_title": job.job_title,
            "required_skills": job.required_skills,
            "candidates_analysis": []
        }

        for score in candidate_scores:
            candidate_match = {
                "candidate_name": score.candidate_name,
                "matched_skills": [],
                "missing_skills": [],
                "match_percentage": 0
            }

            for required_skill in job.required_skills:
                if required_skill in score.skill_scores:
                    candidate_match["matched_skills"].append({
                        "skill": required_skill,
                        "level": score.skill_scores[required_skill]
                    })
                else:
                    candidate_match["missing_skills"].append(required_skill)

            match_pct = (len(candidate_match["matched_skills"]) /
                        len(job.required_skills) * 100 if job.required_skills else 0)
            candidate_match["match_percentage"] = round(match_pct, 1)

            analysis["candidates_analysis"].append(candidate_match)

        return analysis
