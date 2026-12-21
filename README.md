# Prepwise AI Interview

AI-powered interview preparation app with resume analysis, role-specific questions, text and avatar practice interviews, and personalized scorecards—plus a recruiter demo.

Built with Streamlit, Groq, pypdf, Pydantic, and Beyond Presence.

## Setup

1. Create a virtual environment with Python 3.10 or newer.
2. Install dependencies:
   ```powershell
   python -m pip install -r requirements.txt
   ```
3. Copy `.env.example` to `.env`.
4. Add `GROQ_API_KEY`. Add `BEYOND_PRESENCE_API_KEY` only if you intend to use avatar mode. The avatar ID is optional; when omitted, the app selects the first available avatar on your Beyond Presence account.
5. Start the app:
   ```powershell
   streamlit run app.py
   ```

## Features

- Recruiter demo using sample data; works without API credentials
- PDF resume uploads limited to 6 MB, with size and extracted-text validation
- Groq-powered resume analysis and tailored interview questions
- Six-turn text interview with conversation memory
- Beyond Presence avatar sessions with ElevenLabs text-to-speech and a conversational interviewer prompt
- Structured Groq scorecard with downloadable results
- Graceful handling of missing keys and API failures

## Share a public recruiter demo

The **Try recruiter demo** button runs an interactive scripted text interview or embeds Beyond Presence's public avatar demo, alongside sample candidate data and a clearly labeled sample scorecard. The text path uses no external API. The avatar preview is a generic Beyond Presence agent, is not personalized to the sample profile, and sends microphone audio to Beyond Presence. Neither path requires this app's API keys.

To publish a shareable URL with Streamlit Community Cloud:

1. Push this project to a GitHub repository. Do not commit `.env`; it is excluded by `.gitignore`.
2. In Streamlit Community Cloud, create an app from that repository and set the main file to `app.py`.
3. Keep the deployment public if recruiters should be able to open it without signing in.
4. For a demo-only deployment, do not add provider secrets; the recruiter demo works without them.
5. To enable resume analysis or avatar mode, add the required values under the app's Streamlit **Secrets** settings in TOML format:
   ```toml
   GROQ_API_KEY = "your-groq-api-key"
   BEYOND_PRESENCE_API_KEY = "your-beyond-presence-api-key"
   BEYOND_PRESENCE_API_URL = "https://api.bey.dev"
   BEYOND_PRESENCE_AVATAR_ID = ""
   ```
   `BEYOND_PRESENCE_API_KEY` and `BEYOND_PRESENCE_AVATAR_ID` are only needed for avatar mode. Public users may trigger API usage, so review provider quotas and billing before exposing those features.
