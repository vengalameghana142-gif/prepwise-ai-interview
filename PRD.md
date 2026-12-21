Product Requirements Document (PRD): AI Interviewer App

Version: 1.0Status: DraftTarget Stack: Python, Groq API (LLM), Beyond Presence API (Video Avatar)Core Skills Demonstrated: Python Development, Large Language Models (LLMs), Conversational AI (Chatbots), REST API Integration

1. Product Overview

1.1 Vision

To build an intelligent, interactive AI-powered interview preparation platform that simulates realistic job interviews. By parsing a candidate's resume and tailoring questions to a specific target role, the app provides personalized practice in either a text-based chat or a lifelike video avatar format, concluding with an actionable performance scorecard.

1.2 Target Audience

Job seekers preparing for technical or behavioral interviews.

Students and recent graduates looking to practice articulating their resume experiences.

Developers showcasing full-stack AI, API integration, and LLM engineering skills.

1.3 Key Goals & Success Metrics

Personalization: 100% of interview questions must dynamically reference the candidate's target role and extracted resume skills/experiences.

Performance: Low-latency text responses (leveraging Groq's high-speed inference) to keep the conversation natural.

Actionable Feedback: Provide a structured scorecard evaluating communication, technical relevance, and alignment with the target role.

2. User Flow

Candidate Onboarding: The user enters their Full Name.

Role Selection: The user enters or selects the Target Role they are applying for (e.g., Python Backend Developer, Data Scientist).

Resume Upload: The user uploads their Resume in PDF format.

Resume Analysis: The AI parses the PDF, extracts text, and analyzes key skills, projects, and experience using the Groq LLM.

Mode Selection: The user chooses their preferred interview format:

Option A: Text Interview (Real-time chatbot interface)

Option B: Video Interview (Interactive AI video avatar powered by Beyond Presence)

Interview Execution: The AI conducts a multi-turn interview (e.g., 5–7 questions), asking follow-up questions based on the user's answers.

Evaluation & Scorecard: Upon completion, the session ends, and the AI generates a detailed Scorecard summarizing strengths, areas for improvement, and overall ratings.

3. Functional Requirements

3.1 Onboarding & Input Module

Name Input: Text field capturing the user's name (required, non-empty).

Target Role Input: Text field for the job title (required).

File Upload: Accept .pdf files only and enforce a 6 MB maximum file size. Display clear error messages for unsupported formats or corrupted PDFs.

3.2 Resume Parsing & Context Engine

PDF Extraction: Use a Python library (pypdf or PyMuPDF) to extract raw text from the uploaded PDF.

Structured Analysis (Groq LLM): Send the extracted text and target role to Groq to generate a structured candidate profile (JSON) containing:

Key skills

Notable projects/experience

Potential gaps relative to the target role

Initial tailored interview question list

3.3 Interview Modes

A. Text Interview (Chatbot Mode)

Clean, conversational chat UI showing message history (AI Interviewer vs. Candidate).

Real-time message exchange powered by the Groq API.

Conversation Memory: Maintain message history in the session state so the LLM can ask contextual follow-up questions.

Ability for the user to manually end the interview early or automatically conclude after a set number of turns (e.g., 6 questions).

B. Video Interview (Beyond Presence Avatar Mode)

Integrate with the Beyond Presence API to initialize an interactive video avatar session.

Pass the interviewer persona, candidate context (name, target role, resume summary), and system prompt to the Beyond Presence session.

Render the live avatar stream within the app interface so the user can speak and interact face-to-face.

Capture the conversation transcript (if provided by the Beyond Presence session/webhook) to pass to the evaluation engine at the end.

3.4 Scorecard & Evaluation Engine

Triggered automatically when the interview concludes.

Sends the full interview transcript, target role, and resume summary to the Groq LLM with a strict evaluation prompt.

Outputs a structured Scorecard featuring:

Overall Score (e.g., out of 100 or 10)

Category Breakdown:

Technical / Role Knowledge

Communication & Clarity

Resume Alignment

Key Strengths: 2–3 bullet points highlighting what went well.

Areas for Improvement: 2–3 actionable tips.

Final Verdict / Hiring Recommendation: (e.g., Strong Hire, Lean Hire, Needs Practice).

Option to download or restart a new interview session.

4. Technical Architecture & Stack

Component

Technology / Tool

Purpose

Language

Python 3.10+

Core application logic and backend

UI Framework

Streamlit or FastAPI + HTML/JS

Rapid interactive web interface (Streamlit recommended for MVP)

PDF Parser

pypdf or PyMuPDF (fitz)

Extracting text from uploaded PDF resumes

LLM Provider

Groq API (groq Python SDK)

High-speed, free-tier inference (e.g., llama-3.3-70b-versatile)

Video Avatar

Beyond Presence API

Real-time interactive AI video interviewer

Env Management

python-dotenv

Securing API keys (GROQ_API_KEY, BEY_API_KEY)

Data Validation

pydantic

Ensuring structured JSON outputs for the scorecard

5. System Architecture Flow

[User Browser]
      │
      ├── 1. Inputs (Name, Role, PDF)
      ▼
[Python App / Backend]
      ├── 2. PDF Parser (Extracts Text)
      ├── 3. Groq API (Analyzes Resume & Generates System Prompt)
      │
      ├── 4a. Text Mode ────► [Groq Chat Completions Loop] ────┐
      │                                                        │
      └── 4b. Video Mode ───► [Beyond Presence API / WebRTC] ──┼──► 5. Transcript
                                                               ▼
                                                    [Groq Evaluation Prompt]
                                                               │
                                                               ▼
                                                      [Final Scorecard UI]

6. Prompt Engineering Guidelines

6.1 Interviewer Persona Prompt

Role: Professional, encouraging, yet thorough hiring manager for {target_role}.

Context: Candidate name is {user_name}. Resume highlights: {resume_summary}.

Rules:

Ask one question at a time.

Wait for the candidate's response before moving on.

Mix behavioral questions with role-specific technical questions based on their resume.

Keep responses concise so the conversation feels natural.

6.2 Scorecard Evaluation Prompt

Input: {target_role}, {resume_summary}, {full_transcript}.

Output Format: Strict JSON schema containing numeric scores (1–10), strengths (list of strings), improvements (list of strings), and summary (string).

7. Non-Functional Requirements & Edge Cases

API Key Security: Never hardcode API keys; always load via .env or environment variables.

Error Handling: Gracefully handle Groq rate limits (free tier limits), network timeouts, or failed Beyond Presence session initializations with user-friendly retry messages.

Empty/Scanned PDFs: If a PDF yields no extractable text (e.g., an image-only PDF), notify the user and ask them to upload a text-based PDF.

Session State: Maintain state properly across UI reruns so conversation history and uploaded resume data are not lost mid-interview.

8. Suggested Project Structure

ai-interviewer/
├── app.py                  # Main application entry point (UI & routing)
├── .env                    # API keys (GROQ_API_KEY, BEYOND_PRESENCE_API_KEY)
├── requirements.txt        # Python dependencies
├── services/
│   ├── pdf_parser.py       # PDF text extraction logic
│   ├── groq_service.py     # LLM calls (resume analysis, chat, scorecard)
│   └── avatar_service.py   # Beyond Presence API integration
└── utils/
    └── prompts.py          # System prompts for interviewer and evaluator

9. Development Milestones (Roadmap)

Phase 1: Core Setup & Resume ParserSet up Python environment, API keys, onboarding form, and PDF text extraction.

Phase 2: Text Interview (Groq Chatbot)Implement the multi-turn text interview loop with conversation memory and tailored prompts.

Phase 3: Scorecard GenerationBuild the evaluation engine to parse the transcript and display the structured scorecard UI.

Phase 4: Video Avatar Integration (Beyond Presence)Integrate the Beyond Presence API to launch the interactive video interview mode using the candidate context.

Phase 5: Polish & TestingAdd error handling, UI polish, and test with multiple sample resumes and roles.