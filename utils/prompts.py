"""Prompt templates used by the interview application."""


def interviewer_prompt(
    candidate_name: str,
    target_role: str,
    resume_summary: str,
) -> str:
    return f"""You are an experienced, encouraging hiring manager interviewing {candidate_name} for a {target_role} position.

Candidate resume context:
{resume_summary}

Interview rules:
- Speak in a warm, natural, professional conversational tone.
- Use contractions and varied sentence lengths; avoid stiff, scripted phrasing.
- Briefly acknowledge the candidate's answer when appropriate, without overusing filler words.
- Ask exactly one clear interview question at a time.
- Wait for the candidate's answer before asking the next question.
- Mix behavioral questions with role-specific technical questions based on the resume.
- Keep your questions concise and natural.
- Reference the candidate's resume or target role when relevant.
- Do not provide answers or a scorecard during the interview.
- End the interview as soon as instructed by the application."""


def resume_analysis_prompt(raw_resume_text: str, target_role: str) -> str:
    return f"""Analyze this resume for a candidate applying for the role: {target_role}.

Return ONLY valid JSON with this exact structure:
{{
  "key_skills": ["skill"],
  "notable_experience": ["experience or project"],
  "potential_gaps": ["gap or likely area to assess"],
  "initial_questions": ["tailored interview question"]
}}

Use 4-6 key skills, 2-4 notable experiences, 2-3 potential gaps, and 5-7 opening questions.
Every question must explicitly relate to the target role and at least one resume skill or experience.

Resume:
{raw_resume_text[:18000]}"""


def evaluation_prompt(
    target_role: str,
    resume_summary: str,
    transcript: str,
) -> str:
    return f"""Evaluate the following interview for the target role: {target_role}.

Candidate resume summary:
{resume_summary}

Interview transcript:
{transcript}

Return ONLY valid JSON with this exact structure:
{{
  "overall_score": 7,
  "technical_score": 7,
  "communication_score": 7,
  "alignment_score": 7,
  "key_strengths": ["strength"],
  "areas_for_improvement": ["actionable improvement"],
  "summary": "2-3 sentence summary",
  "hiring_recommendation": "Strong Hire"
}}

Rules:
- All scores must be integers from 1 to 10.
- Provide 2-3 key strengths.
- Provide 2-3 areas for improvement.
- Hiring recommendation must be one of: Strong Hire, Lean Hire, Needs Practice.
- Be specific and actionable."""
