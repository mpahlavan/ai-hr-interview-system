"""OpenAI tool definitions for HR interview."""

INTERVIEW_TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "score_technical_skill",
            "description": "Score a candidate's response on a specific technical skill (1-5)",
            "parameters": {
                "type": "object",
                "properties": {
                    "skill_name": {
                        "type": "string",
                        "description": "The technical skill being evaluated"
                    },
                    "score": {
                        "type": "integer",
                        "description": "Score from 1 (novice) to 5 (expert)",
                        "minimum": 1,
                        "maximum": 5
                    },
                    "evidence": {
                        "type": "string",
                        "description": "Quote or summary from candidate's response supporting the score"
                    }
                },
                "required": ["skill_name", "score", "evidence"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "rate_communication",
            "description": "Rate candidate's communication quality",
            "parameters": {
                "type": "object",
                "properties": {
                    "clarity": {
                        "type": "integer",
                        "description": "Clarity of explanation (1-5)",
                        "minimum": 1,
                        "maximum": 5
                    },
                    "conciseness": {
                        "type": "integer",
                        "description": "Conciseness (1-5)",
                        "minimum": 1,
                        "maximum": 5
                    },
                    "notes": {
                        "type": "string",
                        "description": "Specific observations"
                    }
                },
                "required": ["clarity", "conciseness", "notes"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "rate_cultural_fit",
            "description": "Assess candidate's fit with company values",
            "parameters": {
                "type": "object",
                "properties": {
                    "collaboration_score": {
                        "type": "integer",
                        "description": "Team collaboration fit (1-5)",
                        "minimum": 1,
                        "maximum": 5
                    },
                    "learning_mindset": {
                        "type": "integer",
                        "description": "Willingness to learn (1-5)",
                        "minimum": 1,
                        "maximum": 5
                    },
                    "notes": {
                        "type": "string"
                    }
                },
                "required": ["collaboration_score", "learning_mindset", "notes"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "flag_concern",
            "description": "Flag a potential concern or red flag about the candidate",
            "parameters": {
                "type": "object",
                "properties": {
                    "concern_type": {
                        "type": "string",
                        "enum": ["gap_in_knowledge", "overconfidence", "poor_communication", "other"],
                        "description": "Type of concern"
                    },
                    "description": {
                        "type": "string",
                        "description": "Details of the concern"
                    },
                    "severity": {
                        "type": "string",
                        "enum": ["low", "medium", "high"],
                        "description": "Severity level"
                    }
                },
                "required": ["concern_type", "description", "severity"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "mark_interview_complete",
            "description": "Mark interview complete with final impression",
            "parameters": {
                "type": "object",
                "properties": {
                    "overall_fit_score": {
                        "type": "integer",
                        "description": "Overall fit for role (1-5)",
                        "minimum": 1,
                        "maximum": 5
                    },
                    "summary": {
                        "type": "string",
                        "description": "Brief summary of strengths and weaknesses"
                    },
                    "recommendation": {
                        "type": "string",
                        "enum": ["strong_yes", "yes", "maybe", "no"],
                        "description": "Hiring recommendation"
                    }
                },
                "required": ["overall_fit_score", "summary", "recommendation"]
            }
        }
    }
]
