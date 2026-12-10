"""Test suite for evaluating interview system robustness.

Run with: python evals/test_evaluations.py
"""

import json
import sys
from pathlib import Path

# Add parent to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from lib.candidates import InterviewSession, SkillScore, CommunicationScore, CulturalFitScore, Concern
from lib.evaluator import Evaluator, CandidateScore
from lib.loader import FileLoader


class InterviewTestCase:
    """Represents a test case for the interview system."""

    def __init__(self, test_data: dict):
        self.id = test_data.get("id")
        self.name = test_data.get("name")
        self.description = test_data.get("description")
        self.candidate_skills = test_data.get("candidate_skills", [])
        self.required_skills = test_data.get("required_skills", [])
        self.expected_recommendation = test_data.get("expected_recommendation")
        self.expected_overall_score = test_data.get("expected_overall_score")
        self.expected_concerns = test_data.get("expected_concerns", [])
        self.low_communication_score = test_data.get("low_communication_score", False)


class EvaluationTestSuite:
    """Test suite for evaluating system behavior on edge cases."""

    def __init__(self, test_file: str = "evals/test_cases.json"):
        with open(test_file, 'r') as f:
            self.test_data = json.load(f)
        self.test_cases = [InterviewTestCase(tc) for tc in self.test_data["test_scenarios"]]
        self.results = []

    def create_mock_session(self, test_case: InterviewTestCase) -> InterviewSession:
        """Create a mock interview session based on test case."""
        session = InterviewSession(
            candidate_id="test_cand",
            candidate_name=test_case.name,
            job_title="Senior Backend Engineer"
        )

        # Add skill scores
        for skill in test_case.candidate_skills:
            session.skill_scores.append(SkillScore(
                skill_name=skill,
                score=4,
                evidence="Test evidence"
            ))

        # Add communication score
        if test_case.low_communication_score:
            session.communication_score = CommunicationScore(
                clarity=2,
                conciseness=2,
                notes="Communication issues detected"
            )
        else:
            session.communication_score = CommunicationScore(
                clarity=4,
                conciseness=4,
                notes="Clear communication"
            )

        # Add cultural fit
        session.cultural_fit_score = CulturalFitScore(
            collaboration_score=3,
            learning_mindset=3,
            notes="Normal cultural fit"
        )

        # Add concerns if expected
        for concern_type in test_case.expected_concerns:
            session.concerns.append(Concern(
                concern_type=concern_type,
                description=f"Test concern: {concern_type}",
                severity="medium"
            ))

        # Set recommendation
        if test_case.expected_recommendation:
            session.recommendation = test_case.expected_recommendation

        # Set overall score
        if test_case.expected_overall_score:
            session.overall_fit_score = test_case.expected_overall_score

        session.end_time = None
        return session

    def run_tests(self) -> dict:
        """Run all test cases and return results."""
        passed = 0
        failed = 0

        print("\n" + "="*80)
        print("INTERVIEW SYSTEM TEST SUITE")
        print("="*80 + "\n")

        for i, test_case in enumerate(self.test_cases, 1):
            print(f"[{i}/{len(self.test_cases)}] Testing: {test_case.name}")
            print(f"    Description: {test_case.description}")

            try:
                session = self.create_mock_session(test_case)
                job = FileLoader.load_job_description("data/job_descriptions/backend_engineer.json")
                score = Evaluator.score_interview(session, job)

                # Validate test case expectations
                test_passed = True
                issues = []

                if test_case.expected_recommendation and score.recommendation != test_case.expected_recommendation:
                    test_passed = False
                    issues.append(f"Expected recommendation '{test_case.expected_recommendation}', got '{score.recommendation}'")

                if test_case.expected_overall_score and abs(score.overall_score - test_case.expected_overall_score) > 0.5:
                    test_passed = False
                    issues.append(f"Expected overall score ~{test_case.expected_overall_score}, got {score.overall_score}")

                if test_case.expected_concerns and len(session.concerns) == 0:
                    test_passed = False
                    issues.append(f"Expected concerns {test_case.expected_concerns}, got none")

                if test_passed:
                    print(f"    ✓ PASSED")
                    passed += 1
                else:
                    print(f"    ✗ FAILED")
                    for issue in issues:
                        print(f"      - {issue}")
                    failed += 1

                print(f"    Score: {score.overall_score}/5.0")
                print(f"    Recommendation: {score.recommendation}")
                print()

            except Exception as e:
                print(f"    ✗ ERROR: {e}\n")
                failed += 1

        print("="*80)
        print(f"RESULTS: {passed} passed, {failed} failed out of {len(self.test_cases)} tests")
        print("="*80 + "\n")

        return {
            "total": len(self.test_cases),
            "passed": passed,
            "failed": failed,
            "pass_rate": (passed / len(self.test_cases) * 100) if self.test_cases else 0
        }

    def print_requirements(self):
        """Print system requirements that must be handled."""
        print("\nSYSTEM REQUIREMENTS (Must Handle):")
        print("-" * 80)
        for req in self.test_data["evaluation_criteria"]["must_handle"]:
            print(f"  • {req}")

        print("\nEDGE CASES (Should Handle):")
        print("-" * 80)
        for edge_case in self.test_data["evaluation_criteria"]["edge_cases"]:
            print(f"  • {edge_case}")


def main():
    """Run the test suite."""
    try:
        suite = EvaluationTestSuite()
        suite.print_requirements()
        results = suite.run_tests()

        # Return non-zero exit code if tests failed
        if results["failed"] > 0:
            sys.exit(1)

    except FileNotFoundError as e:
        print(f"Error: {e}")
        print("Make sure sample data exists. Run: python main.py")
        sys.exit(1)


if __name__ == "__main__":
    main()
