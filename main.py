"""Main entry point for HR interview system."""

import os
import json
from pathlib import Path
from openai import OpenAI
from dotenv import load_dotenv

from lib.candidates import Candidate, JobDescription
from lib.interviewer import InterviewOrchestrator
from lib.evaluator import Evaluator
from lib.loader import FileLoader, SampleDataGenerator

load_dotenv()

MODEL = os.getenv("MODEL", "gpt-4-turbo")
API_KEY = os.getenv("API_KEY")
BASE_URL = os.getenv("BASE_URL")


def setup_sample_data():
    """Create sample data for demonstration."""
    # Create sample directories
    Path("data/resumes").mkdir(parents=True, exist_ok=True)
    Path("data/job_descriptions").mkdir(parents=True, exist_ok=True)
    Path("results").mkdir(exist_ok=True)

    # Create sample resumes
    for resume_data in SampleDataGenerator.create_sample_resumes():
        name = resume_data["name"].lower().replace(" ", "_")
        with open(f"data/resumes/{name}.txt", "w") as f:
            f.write(resume_data["content"])

    # Create sample job description
    job_data = SampleDataGenerator.create_sample_job_description()
    with open("data/job_descriptions/backend_engineer.json", "w") as f:
        json.dump(job_data, f, indent=2)

    print("✓ Sample data created in data/ directory")


def run_interview_with_candidate(orchestrator: InterviewOrchestrator,
                                candidate: Candidate,
                                job: JobDescription) -> bool:
    """Run an interactive interview with a candidate."""
    print(f"\n{'='*80}")
    print(f"INTERVIEW WITH: {candidate.name}")
    print(f"POSITION: {job.job_title}")
    print(f"{'='*80}\n")

    # Start interview
    session = orchestrator.start_interview(candidate, job)

    # Let AI start with first question
    print("Interviewer: Starting interview...\n")
    response = orchestrator.ask_question()
    print(f"Interviewer: {response}\n")

    # Interactive loop
    question_count = 0
    while question_count < 7 and not orchestrator.is_interview_complete():
        try:
            # Get candidate response
            candidate_response = input("Candidate: ").strip()
            if not candidate_response:
                print("Please provide a response.\n")
                continue

            # Process response and get follow-up
            response = orchestrator.answer_question(candidate_response)
            print(f"\nInterviewer: {response}\n")

            question_count += 1

        except KeyboardInterrupt:
            print("\n\nInterview interrupted by user.")
            return False
        except Exception as e:
            print(f"Error during interview: {e}")
            return False

    # Finalize session
    session = orchestrator.get_interview_session()
    session.end_time = None
    candidate.add_interview(session)

    print(f"\n{'='*80}")
    print("INTERVIEW COMPLETE")
    print(f"Recommendation: {session.recommendation}")
    print(f"Overall Fit: {session.overall_fit_score}/5")
    print(f"{'='*80}\n")

    return True


def batch_interview_mode(candidates: list, job: JobDescription):
    """Run automated interviews with all candidates (non-interactive)."""
    client = OpenAI(api_key=API_KEY, base_url=BASE_URL)
    orchestrator = InterviewOrchestrator(client, model=MODEL)

    print(f"\nStarting batch interview mode for {len(candidates)} candidates")
    print(f"Position: {job.job_title}\n")

    for i, candidate in enumerate(candidates, 1):
        print(f"\n[{i}/{len(candidates)}] Interviewing {candidate.name}...")

        try:
            session = orchestrator.start_interview(candidate, job)

            # Initial questions
            response = orchestrator.ask_question()

            # Simulate Q&A with pre-defined responses
            # In production, these would come from actual candidate responses
            sample_answers = [
                "I have 5 years of Python experience, primarily in building scalable APIs. I'm familiar with async programming and have optimized several endpoints.",
                "I approach system design by first understanding the requirements and constraints. I'd think about scalability, latency, and fault tolerance.",
                "For database design, I consider normalization, indexing strategies, and query patterns. I've worked with both relational and NoSQL databases.",
                "I'm passionate about clean code and testing. I write unit tests and integration tests to ensure reliability.",
                "I value collaboration and communication. I'm always eager to learn from others and help mentor junior engineers."
            ]

            for answer in sample_answers:
                if orchestrator.is_interview_complete():
                    break
                response = orchestrator.answer_question(answer)

            # Get final session
            session = orchestrator.get_interview_session()
            candidate.add_interview(session)

            print(f"  ✓ Interview complete - Recommendation: {session.recommendation}")

        except Exception as e:
            print(f"  ✗ Error interviewing {candidate.name}: {e}")
            continue


def compare_candidates(candidates: list, job: JobDescription):
    """Compare all candidates and generate report."""
    print(f"\n{'='*80}")
    print("CANDIDATE COMPARISON")
    print(f"{'='*80}\n")

    # Score all candidates
    scores = Evaluator.compare_candidates(candidates, job)

    # Print comparison report
    print(Evaluator.generate_comparison_report(scores))

    # Print skill match analysis
    skill_analysis = Evaluator.skill_match_analysis(scores, job)
    print("\nSKILL MATCH ANALYSIS")
    print("-" * 80)
    for candidate_analysis in skill_analysis["candidates_analysis"]:
        print(f"\n{candidate_analysis['candidate_name']}")
        print(f"  Match: {candidate_analysis['match_percentage']}%")
        if candidate_analysis["matched_skills"]:
            print("  Matched Skills:")
            for skill in candidate_analysis["matched_skills"]:
                print(f"    - {skill['skill']}: Level {skill['level']}/5")
        if candidate_analysis["missing_skills"]:
            print("  Missing Skills:")
            for skill in candidate_analysis["missing_skills"]:
                print(f"    - {skill}")

    return scores


def main():
    """Main entry point."""
    if not API_KEY:
        print("Error: API_KEY not set in environment")
        return

    client = OpenAI(api_key=API_KEY, base_url=BASE_URL)

    print("\n" + "="*80)
    print("HR INTERVIEW SYSTEM")
    print("="*80 + "\n")

    # Check if sample data exists, create if not
    if not Path("data/resumes").exists() or not list(Path("data/resumes").glob("*.txt")):
        print("Setting up sample data...\n")
        setup_sample_data()

    # Load candidates and job description
    try:
        candidates = FileLoader.load_resumes("data/resumes")
        job = FileLoader.load_job_description("data/job_descriptions/backend_engineer.json")

        print(f"✓ Loaded {len(candidates)} candidates")
        print(f"✓ Loaded job: {job.job_title}\n")

    except Exception as e:
        print(f"Error loading data: {e}")
        return

    # Choose mode
    print("Interview Modes:")
    print("1. Interactive (conduct interview manually)")
    print("2. Batch (automated interviews with all candidates)")
    print("3. Compare candidates only")

    mode = input("\nSelect mode (1/2/3): ").strip()

    if mode == "1":
        # Interactive mode
        orchestrator = InterviewOrchestrator(client, model=MODEL)
        for candidate in candidates:
            response = input(f"\nInterview {candidate.name}? (y/n): ").strip().lower()
            if response == "y":
                run_interview_with_candidate(orchestrator, candidate, job)
            if input("Continue? (y/n): ").strip().lower() != "y":
                break

    elif mode == "2":
        # Batch mode
        batch_interview_mode(candidates, job)

    elif mode == "3":
        # Just compare
        if not candidates[0].interviews:
            print("No interviews found. Run batch mode first to generate interviews.")
            return

    # Always show comparison
    if any(c.interviews for c in candidates):
        scores = compare_candidates(candidates, job)

        # Save results
        for candidate in candidates:
            FileLoader.save_interview_results(candidate, "results")
        print(f"\n✓ Results saved to results/ directory")

    print("\nDone!")


if __name__ == "__main__":
    main()
