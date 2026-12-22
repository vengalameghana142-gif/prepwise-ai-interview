import streamlit as st
import streamlit.components.v1 as components
from dotenv import load_dotenv

from services.avatar_service import AvatarService, AvatarServiceError
from services.groq_service import GroqService, GroqServiceError
from services.pdf_parser import PDFParseError, extract_text
from utils.prompts import interviewer_prompt


load_dotenv()

st.set_page_config(
    page_title="AI Interviewer",
    page_icon="🎙️",
    layout="wide",
)


def init_state() -> None:
    defaults = {
        "stage": "landing",
        "candidate_name": "",
        "target_role": "",
        "resume_text": "",
        "profile": None,
        "resume_summary": "",
        "mode": "text",
        "messages": [],
        "question_count": 0,
        "avatar_session": None,
        "scorecard": None,
        "interview_transcript": "",
        "demo_mode": False,
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


init_state()
sidebar_style = (
    '[data-testid="stSidebar"] { display: none; }'
    if st.session_state.stage == "landing"
    else ""
)

st.markdown(
    """
    <style>
    .stApp {
        background: radial-gradient(circle at top left, #172554 0%, #0b1020 48%, #090e1a 100%);
        color: #eef2ff;
    }
    [data-testid="stHeader"] { background: transparent; }
    [data-testid="stSidebar"] { background: #10162a; border-right: 1px solid #263150; }
    .hero {
        border: 1px solid rgba(148,163,184,.18);
        border-radius: 22px;
        padding: 34px;
        background: linear-gradient(135deg, rgba(99,102,241,.18), rgba(14,165,233,.08));
        margin-bottom: 22px;
    }
    .panel {
        border: 1px solid rgba(148,163,184,.16);
        border-radius: 16px;
        padding: 18px;
        background: rgba(15,23,42,.72);
        margin-bottom: 12px;
    }
    .score-ring {
        display: inline-flex; align-items: center; justify-content: center;
        width: 150px; height: 150px; border-radius: 50%;
        background: conic-gradient(#818cf8 var(--score), #263150 0);
        margin: 10px auto;
    }
    .score-ring-inner {
        width: 126px; height: 126px; border-radius: 50%;
        background: #10162a; display:flex; align-items:center;
        justify-content:center; flex-direction:column;
    }
    .chat-question {
        border-left: 3px solid #818cf8; padding-left: 12px; margin: 8px 0;
    }
    .tag {
        display:inline-block; border:1px solid #3b486e; border-radius:999px;
        padding:4px 9px; margin:3px; color:#c7d2fe; background:#171f38;
    }
    .block-container { max-width: 1240px; padding-top: 1.6rem; padding-bottom: 3rem; }
    div.stButton > button, div.stFormSubmitButton > button, div.stDownloadButton > button {
        min-height: 46px; border-radius: 14px; padding: .55rem 1rem;
        font-size: .9rem; font-weight: 750; letter-spacing: .01em;
        transition: transform .18s ease, box-shadow .18s ease, border-color .18s ease, background .18s ease;
    }
    button[data-testid^="stBaseButton-primary"] {
        color: #071321 !important;
        background: linear-gradient(115deg, #c4b5fd 0%, #7dd3fc 55%, #67e8c1 100%) !important;
        border: 1px solid #d8f6ff !important;
        box-shadow: 0 7px 22px rgba(103, 232, 193, .18), inset 0 1px 0 rgba(255,255,255,.55);
    }
    button[data-testid^="stBaseButton-primary"] * { color: #071321 !important; }
    button[data-testid^="stBaseButton-secondary"] {
        color: #f5f7ff !important;
        background: linear-gradient(120deg, #263653 0%, #1b2740 100%) !important;
        border: 1px solid #7184a9 !important;
        box-shadow: inset 0 1px 0 rgba(255,255,255,.07);
    }
    button[data-testid^="stBaseButton-secondary"] * { color: #f5f7ff !important; }
    button[data-testid^="stBaseButton"]:hover {
        transform: translateY(-2px);
        border-color: #b7c8f2 !important;
        box-shadow: 0 10px 26px rgba(103, 166, 255, .2);
    }
    button[data-testid^="stBaseButton"]:focus-visible {
        outline: 3px solid #67e8f9 !important; outline-offset: 3px;
    }
    button[data-testid^="stBaseButton"]:disabled {
        opacity: .58; box-shadow: none; transform: none;
    }
    [data-testid="stTextInput"] input, [data-testid="stTextArea"] textarea {
        border-radius: 10px;
        color: #f8fafc !important;
        background: #111a2c !important;
        border: 1px solid #5f7192 !important;
        caret-color: #67e8f9;
    }
    [data-testid="stTextInput"] input::placeholder,
    [data-testid="stTextArea"] textarea::placeholder {
        color: #bac6dc !important;
        opacity: 1;
    }
    [data-testid="stTextInput"] label,
    [data-testid="stTextInput"] label *,
    [data-testid="stTextArea"] label,
    [data-testid="stTextArea"] label *,
    [data-testid="stFileUploader"] label,
    [data-testid="stFileUploader"] label * {
        color: #f1f5f9 !important;
    }
    [data-testid="stTextInput"] input:focus,
    [data-testid="stTextArea"] textarea:focus {
        border-color: #a5b4fc !important;
        box-shadow: 0 0 0 2px rgba(165,180,252,.22);
    }
    [data-testid="stSidebar"] h2 {
        color: #f8fafc !important;
        font-weight: 750;
        letter-spacing: -.02em;
    }
    [data-testid="stSidebar"] p {
        color: #c4cde0 !important;
    }
    [data-testid="stSidebar"] [data-testid="stCaptionContainer"] {
        color: #c4cde0 !important;
    }
    .brand-lockup { display:flex; align-items:center; gap:10px; color:#f8fafc; font-weight:800; letter-spacing:.12em; font-size:.9rem; }
    .brand-mark { display:inline-flex; align-items:center; justify-content:center; width:34px; height:34px; border-radius:11px; color:#0a1020; background:linear-gradient(135deg,#c4b5fd,#67e8f9); font-size:1.15rem; }
    .brand-lockup small { color:#77839e; font-size:.58rem; letter-spacing:.17em; margin-left:2px; }
    .nav-link { display:block; text-align:center; color:#aab4ca !important; text-decoration:none !important; font-size:.86rem; padding:.7rem 0; }
    .nav-link:hover { color:#fff !important; }
    .landing-hero { position:relative; overflow:hidden; display:grid; grid-template-columns:1.08fr .92fr; gap:4rem; align-items:center; padding:4.7rem 3.2rem 3.6rem; margin-top:1.3rem; border:1px solid rgba(148,163,184,.15); border-radius:28px; background:radial-gradient(ellipse at 86% 45%,rgba(99,102,241,.18),transparent 40%),linear-gradient(135deg,rgba(17,25,48,.96),rgba(10,16,31,.96)); }
    .eyebrow { color:#a5b4fc; font-size:.68rem; font-weight:800; letter-spacing:.18em; }
    .eyebrow-dot, .live-dot { display:inline-block; width:7px; height:7px; margin-right:8px; border-radius:50%; background:#67e8c1; box-shadow:0 0 12px rgba(103,232,193,.8); vertical-align:middle; }
    .hero-copy h1 { margin:.9rem 0 1.15rem; color:#f8fafc; font-size:clamp(2.6rem,5vw,4.7rem); line-height:1.04; letter-spacing:-.055em; }
    .hero-copy h1 span, .feature-band h2 span { color:#a5b4fc; }
    .hero-description { max-width:540px; color:#aab4ca; font-size:1.08rem; line-height:1.8; }
    .hero-points { display:flex; flex-wrap:wrap; gap:10px; align-items:center; margin-top:1.8rem; color:#d5dcf0; font-size:.78rem; }
    .hero-points i { width:3px; height:3px; border-radius:50%; background:#687895; }
    .hero-visual { padding:1.25rem; border:1px solid rgba(165,180,252,.2); border-radius:20px; background:linear-gradient(150deg,rgba(32,42,72,.88),rgba(15,23,42,.93)); box-shadow:0 24px 70px rgba(0,0,0,.28); transform:rotate(1deg); }
    .visual-header { display:flex; justify-content:space-between; color:#b6c1d8; font-size:.62rem; font-weight:700; letter-spacing:.1em; }
    .visual-time { color:#7e8ba6; font-size:.55rem; }
    .preview-role { display:flex; align-items:center; gap:12px; margin:1.35rem 0 1.1rem; padding:12px; border:1px solid rgba(148,163,184,.12); border-radius:13px; background:rgba(8,13,26,.42); }
    .preview-icon, .score-spark { display:flex; align-items:center; justify-content:center; width:39px; height:39px; border-radius:12px; color:#c4b5fd; background:rgba(129,140,248,.14); font-size:1.25rem; }
    .preview-role small, .preview-score small, .preview-question small { display:block; margin-bottom:4px; color:#8793ac; font-size:.55rem; letter-spacing:.12em; }
    .preview-role strong, .preview-score strong { color:#f1f5f9; font-size:.83rem; }
    .preview-question { padding:16px; border-radius:14px; background:linear-gradient(140deg,rgba(99,102,241,.14),rgba(15,23,42,.35)); }
    .preview-question p { margin:.5rem 0 .1rem; color:#edf1fb; font-size:.95rem; line-height:1.55; }
    .preview-answer { display:flex; align-items:center; gap:9px; margin:12px 0 1rem auto; padding:10px 12px; width:max-content; max-width:100%; border:1px solid rgba(148,163,184,.15); border-radius:12px; color:#b8c2d7; font-size:.7rem; }
    .answer-avatar { display:inline-flex; width:24px; height:24px; align-items:center; justify-content:center; border-radius:50%; color:#080d18; background:#67e8c1; font-weight:800; }
    .answer-wave { color:#67e8c1; letter-spacing:.08em; }
    .preview-score { display:flex; align-items:center; gap:11px; padding:12px; border:1px solid rgba(148,163,184,.12); border-radius:13px; background:rgba(8,13,26,.42); }
    .score-spark { width:34px; height:34px; color:#6ee7c0; background:rgba(103,232,193,.11); }
    .preview-score strong { font-size:.73rem; }
    .score-arrow { margin-left:auto; color:#6ee7c0; }
    .visual-footnote { margin-top:13px; color:#76839e; text-align:center; font-size:.62rem; }
    .hero-note { margin:0; color:#8490a8; font-size:.76rem; }
    .value-strip { display:grid; grid-template-columns:repeat(3,1fr); gap:1rem; margin:2rem 0 5.2rem; padding:1.35rem 1.6rem; border-top:1px solid rgba(148,163,184,.13); border-bottom:1px solid rgba(148,163,184,.13); }
    .value-strip div { display:flex; align-items:center; justify-content:center; gap:11px; }
    .value-strip strong { color:#a5b4fc; font-size:.72rem; }
    .value-strip span { color:#aab4ca; font-size:.65rem; font-weight:700; letter-spacing:.11em; }
    .section-heading { margin:0 auto 2rem; text-align:center; }
    .section-heading h2, .feature-band h2 { margin:.6rem 0; color:#f8fafc; font-size:2.25rem; letter-spacing:-.04em; }
    .section-heading p { color:#9aa6bd; font-size:.93rem; }
    .step-card { position:relative; height:100%; min-height:250px; padding:1.45rem; border:1px solid rgba(148,163,184,.14); border-radius:18px; background:linear-gradient(145deg,rgba(17,25,47,.9),rgba(12,18,34,.92)); }
    .step-number { position:absolute; top:1.5rem; right:1.5rem; color:#66728b; font-size:.7rem; font-weight:800; }
    .step-icon { display:flex; align-items:center; justify-content:center; width:42px; height:42px; margin:1rem 0 1.1rem; border:1px solid rgba(165,180,252,.2); border-radius:13px; color:#c4b5fd; background:rgba(129,140,248,.1); font-size:1.25rem; }
    .step-card h3 { color:#f1f5f9; font-size:1.05rem; }
    .step-card p { min-height:82px; color:#9aa6bd; font-size:.82rem; line-height:1.65; }
    .step-label { color:#8b9ab7; font-size:.59rem; font-weight:800; letter-spacing:.13em; }
    .feature-band { display:grid; grid-template-columns:1fr 1fr; gap:3rem; align-items:center; margin-top:5.2rem; padding:2.7rem; border:1px solid rgba(148,163,184,.14); border-radius:22px; background:radial-gradient(ellipse at 0% 50%,rgba(99,102,241,.12),transparent 45%),rgba(15,23,42,.66); }
    .feature-band h2 { font-size:2.2rem; }
    .feature-band > div:first-child p { max-width:470px; color:#9aa6bd; font-size:.88rem; line-height:1.75; }
    .feature-list > div { display:flex; align-items:flex-start; gap:14px; padding:13px 0; border-bottom:1px solid rgba(148,163,184,.1); }
    .feature-list > div:last-child { border-bottom:0; }
    .feature-list > div > span { display:flex; width:31px; height:31px; align-items:center; justify-content:center; border-radius:10px; color:#a5b4fc; background:rgba(129,140,248,.11); }
    .feature-list p { margin:0; }
    .feature-list strong, .feature-list small { display:block; }
    .feature-list strong { color:#e7ebf5; font-size:.82rem; }
    .feature-list small { margin-top:4px; color:#8d9ab3; font-size:.72rem; }
    .privacy-note { display:flex; gap:13px; align-items:flex-start; max-width:740px; margin:2rem auto; padding:1rem 1.2rem; border:1px solid rgba(148,163,184,.1); border-radius:14px; color:#a3aec2; background:rgba(15,23,42,.4); }
    .privacy-note > span { color:#a5b4fc; }
    .privacy-note p { margin:0; font-size:.7rem; line-height:1.65; }
    .privacy-note strong { color:#dce3f2; }
    .landing-footer { margin-top:2.5rem; color:#77839a; text-align:center; font-size:.66rem; letter-spacing:.1em; }
    .landing-footer span { color:#a5b4fc; padding:0 6px; }
    @media (max-width: 850px) {
        .landing-hero { grid-template-columns:1fr; gap:2rem; padding:2.5rem 1.5rem; }
        .feature-band { grid-template-columns:1fr; gap:1rem; padding:1.6rem; }
        .value-strip { grid-template-columns:1fr; gap:.9rem; margin-bottom:3.5rem; }
        .value-strip div { justify-content:flex-start; }
    }
    </style>
    """,
    unsafe_allow_html=True,
)
if sidebar_style:
    st.markdown(f"<style>{sidebar_style}</style>", unsafe_allow_html=True)


def resume_summary(profile: dict) -> str:
    skills = ", ".join(profile.get("key_skills", []))
    experience = "; ".join(profile.get("notable_experience", []))
    gaps = ", ".join(profile.get("potential_gaps", []))
    return f"Skills: {skills}. Experience: {experience}. Potential gaps: {gaps}."


def start_demo() -> None:
    profile = {
        "key_skills": [
            "Python and SQL",
            "Data visualization",
            "A/B testing",
        ],
        "notable_experience": [
            "Built a sales dashboard that helped a student team track weekly revenue.",
            "Analyzed 12,000 sample transactions to identify customer retention patterns.",
        ],
        "potential_gaps": [
            "Explain statistical significance and experiment design.",
            "Connect analytical findings to measurable business impact.",
        ],
        "initial_questions": [
            "Jordan, tell me about a project where your analysis changed the way a team made a decision.",
            "How would you design an A/B test to evaluate a new checkout experience?",
            "What steps would you take to investigate a sudden drop in customer retention?",
            "How do you decide whether a result is statistically significant and practically useful?",
            "Tell me about a time you explained a complex finding to a non-technical audience.",
            "If you joined our analytics team, what would you want to learn about the product first?",
        ],
    }
    st.session_state.candidate_name = "Jordan Lee"
    st.session_state.target_role = "Product Data Analyst"
    st.session_state.resume_text = ""
    st.session_state.profile = profile
    st.session_state.resume_summary = resume_summary(profile)
    st.session_state.mode = "text"
    st.session_state.messages = []
    st.session_state.question_count = 0
    st.session_state.avatar_session = None
    st.session_state.scorecard = None
    st.session_state.interview_transcript = ""
    st.session_state.demo_mode = True
    st.session_state.stage = "ready"


def demo_scorecard() -> dict[str, object]:
    return {
        "overall_score": 8,
        "technical_score": 8,
        "communication_score": 8,
        "alignment_score": 9,
        "key_strengths": [
            "Used a clear, structured explanation and connected analysis to a product decision.",
            "Showed practical Python, SQL, and experimentation knowledge.",
            "Communicated findings in an audience-aware way.",
        ],
        "areas_for_improvement": [
            "State assumptions and success metrics before describing an experiment.",
            "Quantify the impact of project outcomes wherever possible.",
        ],
        "summary": (
            "This sample candidate demonstrates strong analytical foundations and "
            "clear communication for a product data analyst role. More precise "
            "metrics and explicit experiment assumptions would make the answers "
            "even more persuasive."
        ),
        "hiring_recommendation": "Lean Hire",
    }


def transcript_text() -> str:
    lines = []
    for message in st.session_state.messages:
        role = "AI Interviewer" if message["role"] == "assistant" else "Candidate"
        lines.append(f"{role}: {message['content']}")
    return "\n".join(lines)


def finish_interview() -> None:
    transcript = transcript_text()
    if not transcript.strip():
        transcript = "Candidate ended the interview before any questions were answered."
    st.session_state.interview_transcript = transcript

    if st.session_state.demo_mode:
        st.session_state.scorecard = demo_scorecard()
        st.session_state.stage = "scorecard"
        st.rerun()

    try:
        groq = GroqService()
        scorecard = groq.evaluate(
            st.session_state.target_role,
            st.session_state.resume_summary,
            transcript,
        )
        st.session_state.scorecard = scorecard.model_dump()
        st.session_state.stage = "scorecard"
        st.rerun()
    except GroqServiceError as exc:
        st.session_state.scorecard_error = str(exc)


with st.sidebar:
    st.markdown("## AI Interviewer")
    st.caption("Your private practice workspace")
    if st.session_state.stage != "landing":
        st.progress(
            {
                "onboarding": 0.2,
                "ready": 0.45,
                "interview": 0.7,
                "scorecard": 1,
            }.get(st.session_state.stage, 0)
        )
    if st.button("↻  Restart session", use_container_width=True):
        for key in list(st.session_state.keys()):
            del st.session_state[key]
        st.rerun()

if st.session_state.stage == "landing":
    nav_logo, nav_how, nav_features, nav_start = st.columns(
        [2.4, 1, 1, 1.15], vertical_alignment="center"
    )
    with nav_logo:
        st.markdown(
            "<div class='brand-lockup'><span class='brand-mark'>✦</span>"
            "<span>PREPWISE</span><small>AI INTERVIEW STUDIO</small></div>",
            unsafe_allow_html=True,
        )
    with nav_how:
        st.markdown("<a class='nav-link' href='#how-it-works'>How it works</a>", unsafe_allow_html=True)
    with nav_features:
        st.markdown("<a class='nav-link' href='#what-you-get'>What you get</a>", unsafe_allow_html=True)
    with nav_start:
        if st.button("🚀  Get started", type="primary", use_container_width=True):
            st.session_state.stage = "onboarding"
            st.rerun()

    st.markdown(
        """
        <section class="landing-hero">
          <div class="hero-copy">
            <div class="eyebrow"><span class="eyebrow-dot"></span> YOUR NEXT INTERVIEW, REHEARSED</div>
            <h1>Show up ready.<br><span>Not just hopeful.</span></h1>
            <p class="hero-description">
              Turn your resume into a realistic practice interview. Get questions
              shaped around the role you want, then leave with feedback you can use.
            </p>
            <div class="hero-points">
              <span>Resume-aware</span><i></i><span>Text or video</span><i></i><span>Actionable feedback</span>
            </div>
          </div>
          <div class="hero-visual">
            <div class="visual-header">
              <span><b class="live-dot"></b> PRACTICE SESSION</span>
              <span class="visual-time">YOUR PACE · YOUR SPACE</span>
            </div>
            <div class="preview-role">
              <div class="preview-icon">✳</div>
              <div><small>PERSONALIZED FOR</small><strong>Your next role</strong></div>
            </div>
            <div class="preview-question">
              <small>AI INTERVIEWER</small>
              <p>“Tell me about a project where you solved a challenging problem.”</p>
            </div>
            <div class="preview-answer"><span class="answer-avatar">Y</span><span>Your experience. Your answer.</span><span class="answer-wave">▂ ▅ ▃ ▆</span></div>
            <div class="preview-score">
              <div class="score-spark">↗</div>
              <div><small>AFTER THE INTERVIEW</small><strong>A scorecard built to help you improve</strong></div>
              <span class="score-arrow">↗</span>
            </div>
            <div class="visual-footnote">A little practice can change the whole conversation.</div>
          </div>
        </section>
        """,
        unsafe_allow_html=True,
    )
    hero_cta, demo_cta, hero_note = st.columns(
        [1.1, 0.9, 2.3], vertical_alignment="center"
    )
    with hero_cta:
        if st.button(
            "✨  Build my practice interview",
            type="primary",
            use_container_width=True,
            key="landing_hero_start",
        ):
            st.session_state.stage = "onboarding"
            st.rerun()
    with demo_cta:
        if st.button(
            "🎬  Try recruiter demo",
            use_container_width=True,
            key="recruiter_demo_start",
        ):
            start_demo()
            st.rerun()
    with hero_note:
        st.markdown(
            "<p class='hero-note'>Start with your resume and the role you’re aiming for. "
            "No setup beyond that.</p>",
            unsafe_allow_html=True,
        )

    st.markdown(
        """
        <div class="value-strip">
          <div><strong>01</strong><span>UNDERSTANDS YOUR EXPERIENCE</span></div>
          <div><strong>02</strong><span>ASKS ROLE-RELEVANT QUESTIONS</span></div>
          <div><strong>03</strong><span>HELPS YOU GET BETTER</span></div>
        </div>
        <div id="how-it-works" class="section-heading">
          <div class="eyebrow">A BETTER WAY TO PREPARE</div>
          <h2>Practice with a purpose.</h2>
          <p>From first upload to final feedback, every step is designed around you.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    step1, step2, step3 = st.columns(3, gap="medium")
    with step1:
        st.markdown(
            "<div class='step-card'><span class='step-number'>01</span>"
            "<div class='step-icon'>⌕</div><h3>Start with your story</h3>"
            "<p>Share your resume and target role. The app extracts your skills, "
            "projects, and experience to create a useful interview brief.</p>"
            "<span class='step-label'>RESUME ANALYSIS</span></div>",
            unsafe_allow_html=True,
        )
    with step2:
        st.markdown(
            "<div class='step-card'><span class='step-number'>02</span>"
            "<div class='step-icon'>◉</div><h3>Practice the conversation</h3>"
            "<p>Choose a text interview or meet a video interviewer. Questions "
            "are tailored to your role and grounded in your background.</p>"
            "<span class='step-label'>TEXT OR VIDEO</span></div>",
            unsafe_allow_html=True,
        )
    with step3:
        st.markdown(
            "<div class='step-card'><span class='step-number'>03</span>"
            "<div class='step-icon'>↗</div><h3>Know what to improve</h3>"
            "<p>Review your role knowledge, communication, and resume alignment, "
            "with strengths and practical next steps.</p>"
            "<span class='step-label'>PERSONAL SCORECARD</span></div>",
            unsafe_allow_html=True,
        )

    st.markdown(
        """
        <div id="what-you-get" class="feature-band">
          <div>
            <div class="eyebrow">MADE FOR THE MOMENT THAT MATTERS</div>
            <h2>Less guessing.<br><span>More confidence.</span></h2>
            <p>Interviews are easier when the questions don’t feel like a surprise.
            Prepwise helps you practice connecting your experience to the opportunity
            in front of you.</p>
          </div>
          <div class="feature-list">
            <div><span>✦</span><p><strong>Questions with context</strong><small>Built from your resume and the role you’re targeting.</small></p></div>
            <div><span>◎</span><p><strong>Practice that feels natural</strong><small>Chat at your pace or try a face-to-face avatar session.</small></p></div>
            <div><span>↗</span><p><strong>Feedback you can act on</strong><small>See what worked and where a stronger answer can help.</small></p></div>
          </div>
        </div>
        <div class="privacy-note">
          <span>✧</span><p><strong>A note on your resume</strong><br>
          Resume text is sent to Groq for AI analysis. Only upload a resume you’re
          comfortable processing through the configured AI provider.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown("<div class='landing-footer'>PREPWISE <span>·</span> Practice makes progress.</div>", unsafe_allow_html=True)

elif st.session_state.stage == "onboarding":
    if st.button("←  Back to overview", key="back_to_landing"):
        st.session_state.stage = "landing"
        st.rerun()
    st.markdown(
        '<div class="hero"><div class="eyebrow">YOUR PRACTICE STARTS HERE</div>'
        "<h1>Let’s get to know your goals.</h1>"
        "<p>Tell us what you’re aiming for and share your resume. We’ll shape a "
        "practice interview around your experience.</p></div>",
        unsafe_allow_html=True,
    )

    col1, col2 = st.columns([1.05, 0.95], gap="large")
    with col1:
        st.markdown('<div class="panel">', unsafe_allow_html=True)
        st.subheader("Candidate details")
        with st.form("resume_analysis_form"):
            name = st.text_input("Full name", placeholder="Alex Morgan")
            role = st.text_input(
                "Target role",
                placeholder="Python Backend Developer",
            )
            uploaded = st.file_uploader(
                "Resume (PDF)",
                type=["pdf"],
                help="Maximum file size: 6 MB",
                max_upload_size=6,
            )
            analyze = st.form_submit_button(
                "📄  Analyze resume",
                type="primary",
                use_container_width=True,
            )
        st.markdown("</div>", unsafe_allow_html=True)

        if analyze:
            if not name.strip():
                st.error("Please enter your full name.")
            elif not role.strip():
                st.error("Please enter your target role.")
            elif uploaded is None:
                st.error("Please upload a PDF resume.")
            elif uploaded.size > 6 * 1024 * 1024:
                st.error("The resume exceeds the 6 MB size limit.")
            elif not uploaded.name.lower().endswith(".pdf"):
                st.error("Please upload a PDF resume.")
            else:
                try:
                    with st.spinner("Reading and analyzing your resume..."):
                        raw_text = extract_text(uploaded.getvalue())
                        groq = GroqService()
                        profile = groq.analyze_resume(raw_text, role.strip())

                    st.session_state.candidate_name = name.strip()
                    st.session_state.target_role = role.strip()
                    st.session_state.resume_text = raw_text
                    st.session_state.profile = profile.model_dump()
                    st.session_state.resume_summary = resume_summary(
                        st.session_state.profile
                    )
                    st.session_state.stage = "ready"
                    st.rerun()
                except PDFParseError as exc:
                    st.error(str(exc))
                except GroqServiceError as exc:
                    st.error(str(exc))
                except Exception as exc:
                    st.error(f"Resume setup failed: {exc}")

    with col2:
        st.markdown('<div class="panel">', unsafe_allow_html=True)
        st.subheader("What you'll get")
        st.markdown(
            "<span class='tag'>Resume-aware questions</span>"
            "<span class='tag'>Real-time chat</span>"
            "<span class='tag'>Avatar interview</span>"
            "<span class='tag'>Actionable scorecard</span>",
            unsafe_allow_html=True,
        )
        st.markdown(
            """
            1. Tell us who you are and what role you want.
            2. We extract the strongest signals from your resume.
            3. Practice through six focused interview questions.
            4. Receive a clear, role-aligned evaluation.
            """
        )
        st.markdown("</div>", unsafe_allow_html=True)

elif st.session_state.stage == "ready":
    profile = st.session_state.profile
    if st.session_state.demo_mode:
        st.info(
            "Recruiter demo · Sample candidate and scripted interview. "
            "No resume upload or API key required."
        )
    st.markdown("## Your interview brief")
    st.caption(
        f"{st.session_state.candidate_name}  |  {st.session_state.target_role}"
    )

    c1, c2 = st.columns([1, 1], gap="large")
    with c1:
        st.markdown('<div class="panel">', unsafe_allow_html=True)
        st.subheader("Key strengths")
        for skill in profile["key_skills"]:
            st.markdown(f"- {skill}")
        st.markdown("</div>", unsafe_allow_html=True)
        st.markdown('<div class="panel">', unsafe_allow_html=True)
        st.subheader("Areas to prepare")
        for gap in profile["potential_gaps"]:
            st.markdown(f"- {gap}")
        st.markdown("</div>", unsafe_allow_html=True)

    with c2:
        st.markdown('<div class="panel">', unsafe_allow_html=True)
        st.subheader("Notable experience")
        for item in profile["notable_experience"]:
            st.markdown(f"- {item}")
        st.markdown("</div>", unsafe_allow_html=True)
        st.subheader("Choose interview mode")
        if st.session_state.demo_mode:
            mode = st.radio(
                "Demo interview format",
                ["Text interview", "Avatar interview"],
                horizontal=True,
                label_visibility="collapsed",
            )
        else:
            mode = st.radio(
                "Interview format",
                ["Text interview", "Video interview"],
                horizontal=True,
                label_visibility="collapsed",
            )
        if st.button("▶  Start interview", type="primary", use_container_width=True):
            st.session_state.mode = "text" if mode == "Text interview" else "video"
            st.session_state.messages = []
            st.session_state.question_count = 0
            st.session_state.stage = "interview"

            if st.session_state.demo_mode and st.session_state.mode == "video":
                st.session_state.avatar_session = {
                    "stream_url": "https://bey.chat/agent/defaultAgent",
                    "demo": True,
                }
            else:
                st.session_state.avatar_session = None
                first_question = profile["initial_questions"][0]
                st.session_state.messages.append(
                    {"role": "assistant", "content": first_question}
                )
                st.session_state.question_count = 1
            st.rerun()

elif st.session_state.stage == "interview":
    if st.session_state.demo_mode and st.session_state.mode == "text":
        st.info(
            "Demo simulation · Answers you type stay in this session. "
            "Interviewer follow-ups are scripted sample responses."
        )
    elif st.session_state.demo_mode:
        st.info(
            "Avatar demo · The public sample agent is not connected to the "
            "sample candidate profile or scorecard."
        )
    st.markdown(
        f"## Interview  <span style='color:#94a3b8;font-size:18px'>"
        f"{st.session_state.candidate_name} · {st.session_state.target_role}</span>",
        unsafe_allow_html=True,
    )

    left, right = st.columns([2.2, 0.8], gap="large")

    with right:
        st.markdown('<div class="panel">', unsafe_allow_html=True)
        if st.session_state.demo_mode and st.session_state.mode == "video":
            st.markdown("### Avatar demo")
            st.caption("Generic public sample · not personalized")
            end_label = "⏹  End avatar preview"
        else:
            st.markdown("### Interview progress")
            st.progress(
                min(st.session_state.question_count / 6, 1.0),
                text=f"{st.session_state.question_count} of 6 questions",
            )
            end_label = "⏹  End interview"
        if st.button(end_label, use_container_width=True):
            finish_interview()
        st.markdown("</div>", unsafe_allow_html=True)

    with left:
        if st.session_state.mode == "text":
            for message in st.session_state.messages:
                with st.chat_message(
                    "assistant" if message["role"] == "assistant" else "user",
                    avatar="🤖" if message["role"] == "assistant" else "👤",
                ):
                    st.markdown(message["content"])

            if st.session_state.question_count <= 6:
                answer = st.chat_input("Type your answer...")
                if answer:
                    st.session_state.messages.append(
                        {"role": "user", "content": answer.strip()}
                    )
                    if st.session_state.question_count >= 6:
                        finish_interview()
                    elif st.session_state.demo_mode:
                        next_question = st.session_state.profile[
                            "initial_questions"
                        ][st.session_state.question_count]
                        st.session_state.messages.append(
                            {"role": "assistant", "content": next_question}
                        )
                        st.session_state.question_count += 1
                    else:
                        try:
                            groq = GroqService()
                            system_prompt = interviewer_prompt(
                                st.session_state.candidate_name,
                                st.session_state.target_role,
                                st.session_state.resume_summary,
                            )
                            reply = groq.interview_reply(
                                st.session_state.messages,
                                system_prompt,
                            )
                            st.session_state.messages.append(
                                {"role": "assistant", "content": reply}
                            )
                            st.session_state.question_count += 1
                        except GroqServiceError as exc:
                            st.error(str(exc))
                    st.rerun()
            else:
                if st.button("📊  Generate my scorecard", type="primary"):
                    finish_interview()
        else:
            if st.session_state.avatar_session is None:
                st.markdown('<div class="panel">', unsafe_allow_html=True)
                st.markdown(
                    "### Start the live avatar session\n"
                    "Beyond Presence will run the interviewer and collect a live conversation."
                )
                if st.button("🎥  Launch avatar", type="primary"):
                    try:
                        system_prompt = interviewer_prompt(
                            st.session_state.candidate_name,
                            st.session_state.target_role,
                            st.session_state.resume_summary,
                        )
                        avatar = AvatarService()
                        session = avatar.create_session(
                            st.session_state.candidate_name,
                            st.session_state.target_role,
                            st.session_state.resume_summary,
                            system_prompt,
                        )
                        st.session_state.avatar_session = session
                        st.rerun()
                    except AvatarServiceError as exc:
                        st.error(str(exc))
                st.markdown("</div>", unsafe_allow_html=True)
            else:
                session = st.session_state.avatar_session
                if session.get("demo"):
                    st.info(
                        "Beyond Presence public avatar demo · This sample avatar "
                        "is not personalized to Jordan's profile. Your microphone "
                        "input goes to Beyond Presence, not to this app."
                    )
                stream_url = (
                    session.get("stream_url")
                    or session.get("session_url")
                    or session.get("embed_url")
                    or session.get("client_url")
                )
                if stream_url:
                    components.iframe(stream_url, height=520)

                st.markdown('<div class="panel">', unsafe_allow_html=True)
                st.subheader("Avatar conversation transcript")
                if session.get("demo"):
                    st.caption(
                        "The public avatar demo does not return its transcript "
                        "to this app. Paste one if you want; otherwise the sample "
                        "scorecard will use illustrative results."
                    )
                transcript = st.text_area(
                    "Paste the transcript from the Beyond Presence session",
                    value=st.session_state.interview_transcript,
                    height=220,
                    label_visibility="collapsed",
                )
                st.session_state.interview_transcript = transcript
                complete_label = (
                    "📊  View sample scorecard"
                    if session.get("demo")
                    else "✅  Complete and evaluate"
                )
                if st.button(complete_label, type="primary"):
                    if session.get("demo"):
                        st.session_state.messages = [
                            {
                                "role": "user",
                                "content": transcript.strip()
                                or "Completed the public Beyond Presence avatar demo; transcript was not provided.",
                            }
                        ]
                        finish_interview()
                    elif transcript.strip():
                        st.session_state.messages = []
                        st.session_state.interview_transcript = transcript.strip()
                        try:
                            groq = GroqService()
                            scorecard = groq.evaluate(
                                st.session_state.target_role,
                                st.session_state.resume_summary,
                                transcript.strip(),
                            )
                            st.session_state.scorecard = scorecard.model_dump()
                            st.session_state.stage = "scorecard"
                            st.rerun()
                        except GroqServiceError as exc:
                            st.error(str(exc))
                    else:
                        st.warning("Paste the conversation transcript before evaluation.")
                st.markdown("</div>", unsafe_allow_html=True)

elif st.session_state.stage == "scorecard":
    scorecard = st.session_state.scorecard

    if not scorecard:
        st.error(
            getattr(
                st.session_state,
                "scorecard_error",
                "The scorecard could not be generated.",
            )
        )
        if st.button("↻  Retry evaluation"):
            finish_interview()
    else:
        if st.session_state.demo_mode:
            st.info(
                "Sample scorecard · This is an illustrative result, not a real "
                "AI evaluation of a candidate."
            )
        st.markdown("## Performance scorecard")
        st.caption(
            f"{st.session_state.candidate_name} · {st.session_state.target_role}"
        )

        top1, top2 = st.columns([0.75, 1.25], gap="large")
        with top1:
            st.markdown('<div class="panel" style="text-align:center">', unsafe_allow_html=True)
            score = scorecard["overall_score"]
            st.markdown(
                f'<div class="score-ring" style="--score:{score * 10}%">'
                f'<div class="score-ring-inner"><h1 style="margin:0">{score}</h1>'
                f'<span>/ 10</span></div></div>',
                unsafe_allow_html=True,
            )
            st.markdown(
                f"### {scorecard['hiring_recommendation']}",
                unsafe_allow_html=True,
            )
            st.markdown("</div>", unsafe_allow_html=True)

        with top2:
            st.markdown('<div class="panel">', unsafe_allow_html=True)
            st.subheader("Category breakdown")
            categories = [
                ("Technical / Role Knowledge", scorecard["technical_score"]),
                ("Communication & Clarity", scorecard["communication_score"]),
                ("Resume Alignment", scorecard["alignment_score"]),
            ]
            for label, value in categories:
                st.markdown(f"**{label}**")
                st.progress(value / 10, text=f"{value} / 10")
            st.markdown("</div>", unsafe_allow_html=True)

        s1, s2 = st.columns(2, gap="large")
        with s1:
            st.markdown('<div class="panel">', unsafe_allow_html=True)
            st.subheader("Key strengths")
            for strength in scorecard["key_strengths"]:
                st.markdown(f"- {strength}")
            st.markdown("</div>", unsafe_allow_html=True)
        with s2:
            st.markdown('<div class="panel">', unsafe_allow_html=True)
            st.subheader("Areas for improvement")
            for improvement in scorecard["areas_for_improvement"]:
                st.markdown(f"- {improvement}")
            st.markdown("</div>", unsafe_allow_html=True)

        st.markdown('<div class="panel">', unsafe_allow_html=True)
        st.subheader("Final summary")
        st.write(scorecard["summary"])
        st.markdown("</div>", unsafe_allow_html=True)

        report = (
            f"AI Interviewer Scorecard\n"
            f"Candidate: {st.session_state.candidate_name}\n"
            f"Role: {st.session_state.target_role}\n"
            f"Overall Score: {scorecard['overall_score']} / 10\n"
            f"Technical: {scorecard['technical_score']} / 10\n"
            f"Communication: {scorecard['communication_score']} / 10\n"
            f"Alignment: {scorecard['alignment_score']} / 10\n"
            f"Recommendation: {scorecard['hiring_recommendation']}\n\n"
            f"Strengths:\n- " + "\n- ".join(scorecard["key_strengths"]) + "\n\n"
            f"Improvements:\n- " + "\n- ".join(scorecard["areas_for_improvement"]) + "\n\n"
            f"Summary:\n{scorecard['summary']}\n"
        )
        b1, b2 = st.columns(2)
        with b1:
            st.download_button(
                "⬇  Download scorecard",
                report,
                file_name="ai-interview-scorecard.txt",
                use_container_width=True,
            )
        with b2:
            if st.button("✨  Start a new interview", type="primary", use_container_width=True):
                for key in list(st.session_state.keys()):
                    del st.session_state[key]
                st.rerun()
