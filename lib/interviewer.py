"""Interview orchestration and conversation management."""

from openai import OpenAI
import json
from typing import Optional
from .candidates import Candidate, InterviewSession, JobDescription
from .tools import INTERVIEW_TOOLS


class InterviewOrchestrator:
    """Orchestrates the interview process with a candidate."""

    def __init__(self, client: OpenAI, model: str = "gpt-4-turbo"):
        self.client = client
        self.model = model
        self.current_session: Optional[InterviewSession] = None
        self.job_description: Optional[JobDescription] = None
        self.messages = []

    def start_interview(self, candidate: Candidate, job: JobDescription) -> InterviewSession:
        """Initialize a new interview session."""
        self.current_session = InterviewSession(
            candidate_id=candidate.candidate_id,
            candidate_name=candidate.name,
            job_title=job.job_title
        )
        self.job_description = job
        self.messages = []

        # Build system prompt
        system_prompt = self._build_system_prompt(candidate, job)
        self.messages.append({
            "role": "system",
            "content": system_prompt
        })

        return self.current_session

    def _build_system_prompt(self, candidate: Candidate, job: JobDescription) -> str:
        """Build the system prompt for the interview."""
        return f"""You are an expert HR interviewer conducting a technical interview.

Candidate: {candidate.name}
Position: {job.job_title}

Required Skills: {', '.join(job.required_skills)}
Nice-to-Have Skills: {', '.join(job.nice_to_have_skills)}

Job Description:
{job.description}

Key Responsibilities:
{chr(10).join(f'- {r}' for r in job.key_responsibilities)}

Your goals:
1. Ask probing questions about the required skills
2. Assess technical knowledge, communication, and cultural fit
3. Use the provided tools to score responses consistently
4. Flag any concerns or red flags
5. After 5-7 questions, mark the interview complete with recommendations

Be professional, thorough, and fair. Ask follow-up questions to understand depth of knowledge."""

    def ask_question(self, question: Optional[str] = None) -> str:
        """Ask a question in the interview (or let AI generate one)."""
        if question:
            # Use provided question
            self.messages.append({
                "role": "user",
                "content": question
            })
            self.current_session.questions_asked.append(question)
        else:
            # Ask AI to generate the first question
            self.messages.append({
                "role": "user",
                "content": "Please start the interview with your first question."
            })

        # Get response with tools
        response = self.client.chat.completions.create(
            model=self.model,
            messages=self.messages,
            tools=INTERVIEW_TOOLS,
            tool_choice="auto",
            temperature=0.7
        )

        # Process response and tool calls
        return self._process_response(response)

    def answer_question(self, answer: str) -> str:
        """Record candidate's answer and get interviewer's response."""
        self.messages.append({
            "role": "user",
            "content": answer
        })
        self.current_session.responses.append(answer)

        # Get AI response with tool calling
        response = self.client.chat.completions.create(
            model=self.model,
            messages=self.messages,
            tools=INTERVIEW_TOOLS,
            tool_choice="auto",
            temperature=0.7
        )

        return self._process_response(response)

    def _process_response(self, response) -> str:
        """Process API response, handle tool calls, and return text."""
        assistant_message = {"role": "assistant", "content": ""}
        interview_response = ""

        # Handle tool calls
        if response.choices[0].message.tool_calls:
            assistant_message["tool_calls"] = []

            for tool_call in response.choices[0].message.tool_calls:
                tool_name = tool_call.function.name
                tool_args = json.loads(tool_call.function.arguments)

                # Store tool call
                assistant_message["tool_calls"].append({
                    "id": tool_call.id,
                    "function": {
                        "name": tool_name,
                        "arguments": tool_call.function.arguments
                    }
                })

                # Process specific tool calls and update session
                self._handle_tool_call(tool_name, tool_args)

                # Add tool result
                self.messages.append({
                    "role": "tool",
                    "tool_use_id": tool_call.id,
                    "content": json.dumps({"status": "recorded"})
                })

        # Get text content
        if response.choices[0].message.content:
            interview_response = response.choices[0].message.content
            assistant_message["content"] = interview_response

        # Add assistant message to conversation
        if assistant_message["content"] or "tool_calls" in assistant_message:
            self.messages.append(assistant_message)

        return interview_response

    def _handle_tool_call(self, tool_name: str, args: dict):
        """Handle specific tool calls and update interview session."""
        if tool_name == "score_technical_skill":
            from .candidates import SkillScore
            skill = SkillScore(
                skill_name=args["skill_name"],
                score=args["score"],
                evidence=args["evidence"]
            )
            self.current_session.skill_scores.append(skill)

        elif tool_name == "rate_communication":
            from .candidates import CommunicationScore
            self.current_session.communication_score = CommunicationScore(
                clarity=args["clarity"],
                conciseness=args["conciseness"],
                notes=args["notes"]
            )

        elif tool_name == "rate_cultural_fit":
            from .candidates import CulturalFitScore
            self.current_session.cultural_fit_score = CulturalFitScore(
                collaboration_score=args["collaboration_score"],
                learning_mindset=args["learning_mindset"],
                notes=args["notes"]
            )

        elif tool_name == "flag_concern":
            from .candidates import Concern
            concern = Concern(
                concern_type=args["concern_type"],
                description=args["description"],
                severity=args["severity"]
            )
            self.current_session.concerns.append(concern)

        elif tool_name == "mark_interview_complete":
            self.current_session.overall_fit_score = args["overall_fit_score"]
            self.current_session.summary = args["summary"]
            self.current_session.recommendation = args["recommendation"]
            self.current_session.end_time = None  # Will set when interview ends

    def is_interview_complete(self) -> bool:
        """Check if interview has been marked complete."""
        return self.current_session.recommendation is not None

    def get_interview_session(self) -> InterviewSession:
        """Get the current interview session."""
        return self.current_session
