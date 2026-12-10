"""Standalone script to compare candidates from saved interview results."""

import json
from pathlib import Path
from lib.candidates import Candidate, InterviewSession
from lib.evaluator import Evaluator
from lib.loader import FileLoader


def load_interview_results(results_dir: str = "results") -> list:
    """Load all interview results from JSON files."""
    candidates = {}
    results_path = Path(results_dir)

    if not results_path.exists():
        raise FileNotFoundError(f"Results directory not found: {results_dir}")

    # Load all interview JSON files
    for json_file in results_path.glob("*.json"):
        with open(json_file, 'r') as f:
            data = json.load(f)

        candidate_id = data.get("candidate_id")
        if candidate_id not in candidates:
            candidates[candidate_id] = Candidate(
                candidate_id=candidate_id,
                name=data.get("candidate_name", "Unknown"),
                email="unknown@example.com",
                resume_path="",
                resume_content=""
            )

        # Reconstruct interview session from JSON
        session = InterviewSession(
            candidate_id=data.get("candidate_id"),
            candidate_name=data.get("candidate_name"),
            job_title=data.get("job_title"),
            start_time=data.get("start_time"),
            end_time=data.get("end_time"),
            questions_asked=data.get("questions_asked", []),
            responses=data.get("responses", []),
            overall_fit_score=data.get("overall_fit_score"),
            summary=data.get("summary"),
            recommendation=data.get("recommendation")
        )

        candidates[candidate_id].add_interview(session)

    return list(candidates.values())


def print_detailed_candidate_report(candidate: Candidate):
    """Print detailed report for a single candidate."""
    if not candidate.interviews:
        return

    interview = candidate.get_latest_interview()

    print(f"\n{'='*80}")
    print(f"CANDIDATE: {candidate.name}")
    print(f"{'='*80}\n")

    print(f"Position: {interview.job_title}")
    print(f"Status: {'Interview Complete' if interview.recommendation else 'In Progress'}\n")

    print("INTERVIEW DETAILS:")
    print(f"  Questions Asked: {len(interview.questions_asked)}")
    print(f"  Responses Recorded: {len(interview.responses)}\n")

    if interview.skill_scores:
        print("SKILL SCORES:")
        for skill in interview.skill_scores:
            print(f"  {skill.skill_name}: {skill.score}/5")
            print(f"    Evidence: {skill.evidence}\n")

    if interview.communication_score:
        print("COMMUNICATION:")
        print(f"  Clarity: {interview.communication_score.clarity}/5")
        print(f"  Conciseness: {interview.communication_score.conciseness}/5")
        print(f"  Notes: {interview.communication_score.notes}\n")

    if interview.cultural_fit_score:
        print("CULTURAL FIT:")
        print(f"  Collaboration: {interview.cultural_fit_score.collaboration_score}/5")
        print(f"  Learning Mindset: {interview.cultural_fit_score.learning_mindset}/5")
        print(f"  Notes: {interview.cultural_fit_score.notes}\n")

    if interview.concerns:
        print("CONCERNS:")
        for concern in interview.concerns:
            print(f"  [{concern.severity.upper()}] {concern.concern_type}")
            print(f"    {concern.description}\n")

    print("FINAL ASSESSMENT:")
    print(f"  Overall Fit: {interview.overall_fit_score}/5")
    print(f"  Recommendation: {interview.recommendation}")
    print(f"  Summary: {interview.summary}\n")


def main():
    """Main entry point for comparison."""
    print("\n" + "="*80)
    print("CANDIDATE COMPARISON ANALYSIS")
    print("="*80 + "\n")

    try:
        # Load interview results
        candidates = load_interview_results()

        if not candidates:
            print("No interview results found. Run main.py to generate interviews first.")
            return

        print(f"Loaded {len(candidates)} candidates with interview data\n")

        # Load job description
        job = FileLoader.load_job_description("data/job_descriptions/backend_engineer.json")

        # Score and compare
        scores = Evaluator.compare_candidates(candidates, job)

        # Print comparison report
        print(Evaluator.generate_comparison_report(scores))

        # Print skill match analysis
        skill_analysis = Evaluator.skill_match_analysis(scores, job)
        print("\nSKILL MATCH ANALYSIS")
        print("-" * 80)
        print(f"Position: {skill_analysis['job_title']}")
        print(f"Required Skills: {', '.join(skill_analysis['required_skills'])}\n")

        for candidate_analysis in skill_analysis["candidates_analysis"]:
            print(f"{candidate_analysis['candidate_name']}")
            print(f"  Overall Match: {candidate_analysis['match_percentage']}%")
            if candidate_analysis["matched_skills"]:
                print("  Matched Skills:")
                for skill in candidate_analysis["matched_skills"]:
                    print(f"    ✓ {skill['skill']}: Level {skill['level']}/5")
            if candidate_analysis["missing_skills"]:
                print("  Missing Skills:")
                for skill in candidate_analysis["missing_skills"]:
                    print(f"    ✗ {skill}")
            print()

        # Print detailed reports for each candidate
        response = input("Print detailed reports for each candidate? (y/n): ").strip().lower()
        if response == "y":
            for candidate in sorted(candidates, key=lambda c: c.candidate_id):
                print_detailed_candidate_report(candidate)

    except FileNotFoundError as e:
        print(f"Error: {e}")
        print("\nMake sure:")
        print("  1. Sample data exists: python main.py (and select setup)")
        print("  2. Interview results exist: python main.py (and run interviews)")
    except Exception as e:
        print(f"Error: {e}")


if __name__ == "__main__":
    main()
