"""Beyond Presence avatar session integration."""

from typing import Any

import requests

from utils.config import get_setting


class AvatarServiceError(RuntimeError):
    """Raised when an avatar session cannot be initialized."""


class AvatarService:
    def __init__(self) -> None:
        self.api_key = get_setting("BEYOND_PRESENCE_API_KEY")
        self.api_url = get_setting(
            "BEYOND_PRESENCE_API_URL", "https://api.bey.dev"
        ).rstrip("/")
        if self.api_url.endswith("/v1"):
            self.api_url = self.api_url[:-3]
        self.avatar_id = get_setting("BEYOND_PRESENCE_AVATAR_ID")

    @property
    def api_v1_url(self) -> str:
        return f"{self.api_url}/v1"

    @property
    def headers(self) -> dict[str, str]:
        return {
            "x-api-key": self.api_key,
            "Content-Type": "application/json",
        }

    def _available_avatar_id(self) -> str:
        try:
            response = requests.get(
                f"{self.api_v1_url}/avatars",
                headers=self.headers,
                params={"limit": 50},
                timeout=30,
            )
        except requests.Timeout as exc:
            raise AvatarServiceError(
                "Beyond Presence timed out while listing available avatars."
            ) from exc
        except requests.RequestException as exc:
            raise AvatarServiceError(
                "Could not reach Beyond Presence. Please check the network and retry."
            ) from exc

        if not response.ok:
            self._raise_response_error(response, "list available avatars")

        try:
            avatars = response.json().get("data", [])
        except (ValueError, AttributeError) as exc:
            raise AvatarServiceError(
                "Beyond Presence returned an invalid avatar list."
            ) from exc

        available_avatars = [
            avatar
            for avatar in avatars
            if avatar.get("status") == "available" and avatar.get("id")
        ]
        for visibility in ("public", "private"):
            for avatar in available_avatars:
                if avatar.get("visibility") == visibility:
                    return avatar["id"]
        raise AvatarServiceError(
            "No available Beyond Presence avatar was found. Set "
            "BEYOND_PRESENCE_AVATAR_ID in your .env file to an available avatar ID."
        )

    @staticmethod
    def _raise_response_error(response: requests.Response, action: str) -> None:
        try:
            detail = response.json().get("detail")
        except (ValueError, AttributeError):
            detail = None
        explanation = f": {detail}" if detail else ""
        if response.status_code == 401:
            raise AvatarServiceError(
                "Beyond Presence rejected the API key (401). Confirm that "
                "BEYOND_PRESENCE_API_KEY is a valid Beyond Presence Studio API key."
            )
        raise AvatarServiceError(
            f"Could not {action} ({response.status_code}){explanation}"
        )

    def create_session(
        self,
        candidate_name: str,
        target_role: str,
        resume_summary: str,
        system_prompt: str,
    ) -> dict[str, Any]:
        if not self.api_key:
            raise AvatarServiceError(
                "BEYOND_PRESENCE_API_KEY is missing. Add it to your local .env "
                "file or Streamlit Cloud secrets."
            )

        avatar_id = self.avatar_id or self._available_avatar_id()
        personalized_prompt = (
            f"{system_prompt}\n\n"
            f"Candidate name: {candidate_name}\n"
            f"Target role: {target_role}\n"
            f"Resume summary: {resume_summary}"
        )
        payload = {
            "name": f"{candidate_name} - {target_role} Interview"[:100],
            "avatar_id": avatar_id,
            "system_prompt": personalized_prompt[:10000],
            "tts": {"type": "elevenlabs"},
            "max_session_length_minutes": 30,
        }
        try:
            response = requests.post(
                f"{self.api_v1_url}/agents",
                headers=self.headers,
                json=payload,
                timeout=30,
            )
        except requests.Timeout as exc:
            raise AvatarServiceError(
                "Beyond Presence timed out while creating the avatar session."
            ) from exc
        except requests.RequestException as exc:
            raise AvatarServiceError(
                "Could not reach Beyond Presence. Please check the network and retry."
            ) from exc

        if not response.ok:
            self._raise_response_error(response, "create the interviewer agent")

        try:
            data = response.json()
        except ValueError as exc:
            raise AvatarServiceError(
                "Beyond Presence returned an invalid interviewer-agent response."
            ) from exc

        agent_id = data.get("id")
        if not agent_id:
            raise AvatarServiceError(
                "Beyond Presence created no agent ID. Check the API response and retry."
            )
        data["stream_url"] = f"https://bey.chat/{agent_id}"
        return data
