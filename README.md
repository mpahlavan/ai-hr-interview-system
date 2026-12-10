# HR Interview System

A scalable, tool-based HR interview system that conducts interviews with candidates, scores them consistently, and compares them for a given role.

## Architecture

```
hr-interview/
├── lib/
│   ├── tools.py              # OpenAI tool definitions for interview
│   ├── candidates.py         # Data models for candidates, jobs, interviews
│   ├── interviewer.py        # Interview orchestration with tool calling
│   ├── evaluator.py          # Scoring and comparison logic
│   └── loader.py             # File loading utilities
├── evals/
│   ├── scoring_rubric.json   # Scoring definitions and thresholds
│   ├── test_cases.json       # Test scenarios for edge cases
│   └── test_evaluations.py   # Evaluation test suite
├── data/
│   ├── resumes/              # Candidate resume files
│   └── job_descriptions/     # Job description JSON files
├── results/                  # Interview results (JSON)
└── main.py                   # Entry point
```

## Key Features

### 1. **OpenAI Tools Integration**
The system uses OpenAI function calling to structure interview evaluations:
- `score_technical_skill` - Rate specific skills (1-5)
- `rate_communication` - Assess clarity and conciseness
- `rate_cultural_fit` - Evaluate collaboration and learning mindset
- `flag_concern` - Track red flags and concerns
- `mark_interview_complete` - Finalize with recommendation

### 2. **Extensible Data Models**
- **Candidate**: Tracks resume and interview history
- **InterviewSession**: Captures questions, responses, and scores
- **JobDescription**: Defines requirements and skills
- **SkillScore, CommunicationScore, CulturalFitScore**: Detailed scoring

### 3. **Scoring Framework**
- Skill-based scoring (1-5 for each required skill)
- Communication quality assessment
- Cultural fit evaluation
- Concern tracking with severity levels
- Weighted overall score calculation (50% skills, 25% communication, 25% cultural fit)

### 4. **Evaluation & Comparison**
- Automatic scoring of completed interviews
- Skill match analysis against job requirements
- Ranking of candidates
- Detailed comparison reports

### 5. **Test Cases for Future Problems**
The `evals/test_cases.json` defines scenarios the system must handle:
- Overconfident candidates
- Communication issues
- Skill mismatches
- Negative attitudes
- Edge cases like incomplete interviews

## Setup

### Prerequisites
```bash
pip install openai python-dotenv
```

### Environment Variables
Create `.env`:
```
MODEL=gpt-4-turbo
API_KEY=your_openai_api_key
BASE_URL=your_openai_base_url
```

## Usage

### 1. Interactive Interview Mode
```bash
python main.py
# Select option 1
# Answer prompts for each candidate
```

### 2. Batch Interview Mode (Automated)
```bash
python main.py
# Select option 2
# Runs interviews with pre-defined responses for all candidates
```

### 3. Candidate Comparison
After interviews:
```bash
python main.py
# Select option 3
# Shows ranked candidates with skill match analysis
```

### 4. Test Evaluations
Test system robustness against edge cases:
```bash
python evals/test_evaluations.py
```

## Sample Data

Sample data is auto-generated on first run:
- 3 sample candidates with resumes
- 1 job description (Senior Backend Engineer)

Stored in:
- `data/resumes/*.txt` - Resume files
- `data/job_descriptions/backend_engineer.json` - Job spec

## Results

Interview results are saved to `results/` as JSON:
```
results/
├── cand_001_interview_1.json
├── cand_002_interview_1.json
└── cand_003_interview_1.json
```

Each contains:
- Questions asked
- Responses given
- Skill scores with evidence
- Communication scores
- Cultural fit assessment
- Concerns flagged
- Overall recommendation

## Workflow Example

1. **Setup**: System loads resumes and job description
2. **Interview**: For each candidate, AI interviewer:
   - Asks 5-7 questions about required skills
   - Uses tools to score each response
   - Flags concerns as they arise
   - Marks interview complete with recommendation
3. **Scoring**: Each interview scored on:
   - Technical skills (required + nice-to-have)
   - Communication quality
   - Cultural fit indicators
   - Red flags/concerns
4. **Comparison**: Candidates ranked by overall score with:
   - Skill match percentage
   - Communication quality
   - Cultural fit score
   - Recommendation

## Extending the System

### Add New Evaluation Tools
Edit `lib/tools.py` to add evaluation functions the interviewer can call.

### Change Scoring Weights
In `lib/evaluator.py`, modify the weighted average in `score_interview()`:
```python
overall = (avg_skill * 0.5 + comm_score * 0.25 + cultural_score * 0.25)
```

### Add New Job Descriptions
Create JSON files in `data/job_descriptions/`:
```json
{
  "job_title": "Role Name",
  "job_id": "unique_id",
  "required_skills": [...],
  "nice_to_have_skills": [...],
  "description": "...",
  "key_responsibilities": [...]
}
```

### Add Test Cases
Add scenarios to `evals/test_cases.json` to test new edge cases.

## Design Decisions

1. **Tool-Based Scoring**: Using OpenAI tools ensures consistent, structured evaluation vs free-form text analysis.

2. **Modular Architecture**: Each component (tools, data, interview, evaluation) is separate for testability and extensibility.

3. **Evaluation Framework**: JSON-based rubrics make it easy to adjust scoring criteria without code changes.

4. **Test Cases**: Predefined scenarios help validate system handles edge cases (overconfidence, communication issues, etc.).

## Future Enhancements

- Persist interview state to resume interrupted sessions
- Add multi-round interviews (screening → technical → behavioral)
- Support resume parsing from PDFs
- Add video interview support
- Integrate with HRIS systems
- Generate interview transcripts
- Track interviewer consistency/bias
