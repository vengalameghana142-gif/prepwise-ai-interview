"""Groq-backed resume analysis, interview chat, and evaluation."""

import json
from typing import Any

from groq import Groq
from pydantic import BaseModel, Field, ValidationError

from utils.config import get_setting
from utils.prompts import (
    evaluation_prompt,
    resume_analysis_prompt,
)


class CandidateProfile(BaseModel):
    key_skills: list[str]
    notable_experience: list[str]
    potential_gaps: list[str]
    initial_questions: list[str]


class Scorecard(BaseModel):
    overall_score: int = Field(ge=1, le=10)
    technical_score: int = Field(ge=1, le=10)
    communication_score: int = Field(ge=1, le=10)
    alignment_score: int = Field(ge=1, le=10)
    key_strengths: list[str]
    areas_for_improvement: list[str]
    summary: str
    hiring_recommendation: str


class GroqServiceError(RuntimeError):
    """Raised when Groq is unavailable or returns invalid structured output."""


class GroqService:
    def __init__(self, model: str = "openai/gpt-oss-120b") -> None:
        api_key = get_setting("GROQ_API_KEY")
        if not api_key:
            raise GroqServiceError(
                "GROQ_API_KEY is missing. Add it to your local .env file or "
                "Streamlit Cloud secrets."
            )
        self.client = Groq(api_key=api_key)
        self.model = model

    def _complete_json(self, prompt: str) -> dict[str, Any]:
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": prompt}],
                temperature=0.2,
                response_format={"type": "json_object"},
            )
            content = response.choices[0].message.content or ""
            content = content.strip()
            if content.startswith("```"):
                lines = content.splitlines()
                if lines and lines[0].startswith("```"):
                    lines = lines[1:]
                if lines and lines[-1].strip() == "```":
                    lines = lines[:-1]
                content = "\n".join(lines).strip()
            data = json.loads(content)
            if not isinstance(data, dict):
                raise GroqServiceError(
                    "The AI returned an unexpected response. Please try again."
                )
            return data
        except json.JSONDecodeError as exc:
            raise GroqServiceError("The AI returned invalid JSON. Please try again.") from exc
        except Exception as exc:
            if isinstance(exc, GroqServiceError):
                raise
            message = str(exc)
            if "429" in message or "rate" in message.lower():
                raise GroqServiceError(
                    "Groq's rate limit was reached. Please wait briefly and retry."
                ) from exc
            if "timeout" in message.lower():
                raise GroqServiceError(
                    "Groq timed out. Please check your connection and retry."
                ) from exc
            if "401" in message or "invalid_api_key" in message.lower():
                raise GroqServiceError(
                    "GROQ_API_KEY is invalid. Add a valid key to your local .env "
                    "file or Streamlit secrets."
                ) from exc
            if "404" in message or "model" in message.lower():
                raise GroqServiceError(
                    "The configured Groq model is unavailable. Check the model name "
                    "or try the app again later."
                ) from exc
            raise GroqServiceError(f"Groq request failed: {message}") from exc

    def analyze_resume(self, raw_resume_text: str, target_role: str) -> CandidateProfile:
        data = self._complete_json(
            resume_analysis_prompt(raw_resume_text, target_role)
        )
        try:
            return CandidateProfile.model_validate(data)
        except ValidationError as exc:
            raise GroqServiceError(
                "The resume analysis did not match the required format."
            ) from exc

    def interview_reply(
        self,
        messages: list[dict[str, str]],
        system_prompt: str,
    ) -> str:
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[{"role": "system", "content": system_prompt}, *messages],
                temperature=0.7,
                max_tokens=500,
            )
            return response.choices[0].message.content or ""
        except Exception as exc:
            message = str(exc)
            if "429" in message or "rate" in message.lower():
                raise GroqServiceError(
                    "Groq's rate limit was reached. Please wait briefly and retry."
                ) from exc
            raise GroqServiceError(f"Groq request failed: {message}") from exc

    def evaluate(
        self,
        target_role: str,
        resume_summary: str,
        transcript: str,
    ) -> Scorecard:
        data = self._complete_json(
            evaluation_prompt(target_role, resume_summary, transcript)
        )
        try:
            scorecard = Scorecard.model_validate(data)
        except ValidationError as exc:
            raise GroqServiceError(
                "The scorecard response did not match the required format."
            ) from exc

        allowed = {"Strong Hire", "Lean Hire", "Needs Practice"}
        if scorecard.hiring_recommendation not in allowed:
            raise GroqServiceError(
                "The scorecard contained an unsupported hiring recommendation."
            )
        return scorecard
