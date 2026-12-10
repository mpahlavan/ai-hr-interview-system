# HR Interview System - Design Document

## Overview

This refactored HR interview system transforms a basic chat interface into a production-ready interview orchestration platform with:
- Structured tool-based evaluation
- Extensible scoring framework
- Comprehensive test coverage for edge cases
- Modular architecture for future enhancements

## Key Improvements Over Original

### Original (`hr-interview.py`)
- Basic OpenAI chat interface
- Interactive loop only
- No structured evaluation
- No data persistence
- No comparison capability

### Refactored System
- ✅ **Tool-based evaluation** (5 specialized interview tools)
- ✅ **Structured data models** (Candidate, Job, Interview, Scores)
- ✅ **Extensible scoring framework** (JSON-based rubrics)
- ✅ **Modular architecture** (lib/, evals/, data/)
- ✅ **Batch interview capability**
- ✅ **Automated candidate comparison**
- ✅ **Test suite for edge cases** (10 test scenarios)
- ✅ **Result persistence** (JSON export)

## Architecture Components

### 1. Tools Layer (`lib/tools.py`)
Defines OpenAI function calling tools for structured evaluation:

```
score_technical_skill(skill_name, score 1-5, evidence)
rate_communication(clarity 1-5, conciseness 1-5, notes)
rate_cultural_fit(collaboration 1-5, learning_mindset 1-5, notes)
flag_concern(concern_type, description, severity)
mark_interview_complete(overall_fit_score, summary, recommendation)
```

**Why**: Tool-based evaluation ensures consistency. The interviewer always uses the same framework for scoring, reducing variance vs free-form text analysis.

### 2. Data Models (`lib/candidates.py`)
Structured data classes:

```
Candidate
  ├── candidate_id
  ├── name, email
  ├── resume_path, resume_content
  └── interviews: List[InterviewSession]

InterviewSession
  ├── candidate_id, candidate_name, job_title
  ├── questions_asked: List[str]
  ├── responses: List[str]
  ├── skill_scores: List[SkillScore]
  ├── communication_score: CommunicationScore
  ├── cultural_fit_score: CulturalFitScore
  ├── concerns: List[Concern]
  ├── overall_fit_score: int (1-5)
  ├── recommendation: str (strong_yes/yes/maybe/no)
  └── summary: str

JobDescription
  ├── job_title, job_id
  ├── required_skills: List[str]
  ├── nice_to_have_skills: List[str]
  ├── description: str
  └── key_responsibilities: List[str]
```

**Why**: Strongly typed data enables:
- IDE autocompletion and type checking
- JSON serialization for persistence
- Clear contracts between components

### 3. Interviewer Orchestration (`lib/interviewer.py`)
Manages interview conversation flow:

```
InterviewOrchestrator
  ├── start_interview(candidate, job) → InterviewSession
  ├── ask_question(question) → str
  ├── answer_question(answer) → str
  ├── _process_response(response) → str (handles tool calls)
  ├── _handle_tool_call(tool_name, args) (updates session)
  └── is_interview_complete() → bool
```

**Why**: Separates interview logic from API handling. Tool calls update the session state automatically, ensuring all scoring is captured.

### 4. Evaluation & Comparison (`lib/evaluator.py`)
Scores and ranks candidates:

```python
Evaluator.score_interview(session, job) → CandidateScore
  # Weighted score: 50% skill + 25% communication + 25% cultural fit
  # Penalty for high-severity concerns
  
Evaluator.compare_candidates(candidates, job) → List[CandidateScore]
  # Rank candidates by overall score
  
Evaluator.skill_match_analysis(scores, job) → Dict
  # For each required skill, track who has it and at what level
```

**Why**: Automated scoring removes bias. Clear methodology is reproducible and auditable.

### 5. File Loading (`lib/loader.py`)
Loads from filesystem and generates sample data:

```
FileLoader.load_resumes(dir) → List[Candidate]
FileLoader.load_job_description(file) → JobDescription
FileLoader.save_interview_results(candidate, dir)

SampleDataGenerator.create_sample_job_description()
SampleDataGenerator.create_sample_resumes()
```

**Why**: Decouples data loading from interview logic. Enables testing without real data.

### 6. Evaluation Framework (`evals/`)
Extensible scoring rules and test cases:

**scoring_rubric.json**:
- Skill level definitions (1-5)
- Communication dimensions (clarity, conciseness)
- Cultural fit dimensions (collaboration, learning)
- Recommendation thresholds (strong_yes → no)

**test_cases.json** (10 scenarios):
1. Overconfident candidate (should detect overconfidence)
2. Honest about limitations (should rate positively)
3. Communication issues (should flag poor communication)
4. Job hopper (should flag pattern)
5. Skill mismatch (should recommend "maybe")
6. Perfect candidate (should recommend "strong_yes")
7. Ambiguous answers (should probe deeper)
8. Negative attitude (should flag cultural concern)
9. Incomplete interview (should recommend "no")
10. Exceptional problem solving (should score high)

**test_evaluations.py**: Runs all test cases against the system

**Why**: 
- Rubric is source of truth for scoring (easy to update)
- Test cases validate system handles edge cases
- Future maintainers understand what the system should do

## Workflow

### Single Interview (Interactive Mode)
```
user → start_interview(candidate, job)
     ↓
     [AI generates first question]
     ↓
user → [candidate response]
     ↓
     [AI evaluates, calls tools]
     ↓ (tool_call: score_technical_skill)
     [session.skill_scores updated]
     ↓
     [AI generates follow-up]
     ↓
     (repeat 5-7 times)
     ↓
     [AI calls mark_interview_complete]
     ↓
     session.recommendation = "strong_yes" | "yes" | "maybe" | "no"
```

### Batch Interviews (Automated Mode)
```
for each candidate:
  - Run interview with pre-defined responses
  - Save session to candidate.interviews
```

### Comparison
```
candidates → Evaluator.compare_candidates() → ranked scores
         ↓
         Skill match analysis
         ↓
         Detailed report
```

## Scoring Methodology

**Overall Score (1-5)**:
```
score = (avg_skill_score * 0.5) + (communication_score * 0.25) + (cultural_fit_score * 0.25)
score = max(1, score - (high_concern_count * 0.5))
```

**Components**:
- **Skills**: Average of all skill scores (1-5)
- **Communication**: Average of clarity and conciseness (1-5)
- **Cultural Fit**: Average of collaboration and learning mindset (1-5)
- **Concerns**: Each high-severity concern reduces overall by 0.5

**Recommendation**:
```
4.5+:        strong_yes (80%+ required skills)
3.5-4.5:     yes (60%+ required skills)
2.5-3.5:     maybe (40%+ required skills)
<2.5:        no
```

## Extensibility Points

### 1. Add New Evaluation Tools
Edit `lib/tools.py` - add new function definitions
AI automatically learns to use them

### 2. Add New Job Types
Create `data/job_descriptions/role_name.json`
System auto-loads and uses it

### 3. Adjust Scoring Weights
Edit `lib/evaluator.py` → `score_interview()` method
Change the percentages in weighted average

### 4. Add Test Cases
Add scenarios to `evals/test_cases.json`
Run `python evals/test_evaluations.py` to validate

### 5. Add Interview Rounds
Currently supports 1 interview per candidate
Easy to extend: `InterviewSession.round_number`

## Handling Future Unseen Problems

### Edge Cases Covered (via Test Suite):

1. **Overconfidence**: Tool `flag_concern("overconfidence")` detects when candidate claims expertise without evidence

2. **Poor Communication**: Tool `rate_communication()` captures clarity/conciseness issues

3. **Skill Gaps**: `score_technical_skill()` with low scores + evidence flagged

4. **Cultural Misfit**: `rate_cultural_fit()` assesses collaboration/learning mindset

5. **Red Flags**: `flag_concern()` with configurable severity (low/medium/high)

6. **Incomplete Interview**: Session tracking allows detection of dropped/unresponsive candidates

### Design for Extensibility:

The system is built to handle new problems:
- **New concerns**: Add to `concern_type` enum in tools
- **New dimensions**: Add new tool functions in `lib/tools.py`
- **New job types**: Just add new JSON file
- **New rubrics**: Update `evals/scoring_rubric.json`

## Data Flow Diagram

```
Candidates (resumes) ──┐
Job Description ───────┤
                       ├──> InterviewOrchestrator ──> AI Model
                       │       ↓
                       │    Tool Calls
                       │       ↓
                       └──> InterviewSession (scores, concerns)
                              ↓
                         Candidate.interviews
                              ↓
                         Evaluator.score_interview()
                              ↓
                         CandidateScore (ranked)
                              ↓
                         Comparison Report
```

## Files Created

```
lib/
  ├── __init__.py              (package init)
  ├── tools.py                 (5 tool definitions)
  ├── candidates.py            (data models)
  ├── interviewer.py           (orchestration)
  ├── evaluator.py             (scoring & comparison)
  └── loader.py                (file I/O)

evals/
  ├── scoring_rubric.json      (scoring definitions)
  ├── test_cases.json          (10 edge case scenarios)
  └── test_evaluations.py      (test runner)

data/
  ├── resumes/                 (candidate resumes)
  └── job_descriptions/        (job specs)

results/                        (interview JSON output)

main.py                         (entry point - 3 modes)
compare.py                      (standalone comparison)
README.md                       (usage guide)
SYSTEM_DESIGN.md               (this file)
.env.example                    (config template)
```

## Running the System

### Setup
```bash
cp .env.example .env
# Edit .env with your OpenAI credentials
pip install openai python-dotenv
```

### Run
```bash
python main.py              # Interactive, batch, or comparison modes
python evals/test_evaluations.py  # Run test suite
python compare.py           # Analyze saved results
```

## Future Enhancements

1. **Multi-round Interviews**: Screening → Technical → Behavioral
2. **Video Analysis**: Support video interview recording/transcription
3. **Resume Parsing**: Auto-extract skills from PDF resumes
4. **Consistency Checking**: Track if interviewer is biased across candidates
5. **HRIS Integration**: Push results to ATS systems
6. **Competitor Scoring**: Import external candidate scores for comparison
7. **Feedback Generation**: Auto-generate interview feedback for candidates
8. **Statistical Analysis**: Correlation between interview scores and job performance
