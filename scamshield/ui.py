"""Warm, calm, full-screen, Twilio-inspired XSS-safe HTML renderers and CSS for ScamShield."""

from __future__ import annotations

import html

from scamshield.analyzer import LiveCallAdvice, RiskLevel, ScamAnalysis
from scamshield.prompts import normalize_language

CUSTOM_CSS = """
@view-transition {
    navigation: auto;
}

@keyframes ssFadeIn {
    from {
        opacity: 0;
    }
    to {
        opacity: 1;
    }
}

@keyframes ssResultGlide {
    from {
        opacity: 0;
        transform: translateY(6px);
    }
    to {
        opacity: 1;
        transform: translateY(0);
    }
}

.gradio-container {
    --body-background-fill: #FAF6F0;
    background-color: #FAF6F0 !important;
    font-family: 'Segoe UI', system-ui, -apple-system, BlinkMacSystemFont, sans-serif !important;
    max-width: 100% !important;
    box-sizing: border-box !important;
    color: #1F1A17;
}

/* Scope input styling strictly to ScamShield textboxes, never Gradio Settings controls */
.ss-input-box textarea {
    background-color: #FFFDF9 !important;
    border-color: #DFD5C7 !important;
    color: #1F1A17 !important;
    font-size: 17px !important;
    line-height: 1.55 !important;
}

/* Warm Twilio-inspired full-screen Home page */
.tw-home-wrap {
    width: 100%;
    padding: 6px 0 24px 0;
    animation: ssFadeIn 0.24s ease-out;
}

.tw-brand-row {
    display: flex;
    align-items: center;
    gap: 12px;
    margin-bottom: 18px;
}

.tw-brand-name {
    font-size: 24px;
    font-weight: 800;
    letter-spacing: -0.4px;
    color: #1F1A17;
}

.tw-brand-tag {
    font-size: 13px;
    font-weight: 700;
    color: #92400E;
    background: #FEF3C7;
    border: 1px solid #FDE68A;
    padding: 4px 10px;
    border-radius: 999px;
}

.tw-hero {
    display: grid;
    grid-template-columns: 1.22fr 0.98fr;
    gap: 40px;
    align-items: center;
    background: linear-gradient(135deg, #F6EFE4 0%, #EFE4D4 100%);
    border: 1px solid #DFD2BF;
    border-radius: 24px;
    padding: 40px 46px;
    margin-bottom: 30px;
    box-shadow: 0 8px 28px rgba(45, 34, 24, 0.05);
}

@media (max-width: 900px) {
    .tw-hero {
        grid-template-columns: 1fr;
        padding: 28px 22px;
    }
}

.tw-eyebrow {
    display: inline-block;
    background: #FFFDF9;
    color: #115E59;
    border: 1px solid #C8DDD9;
    font-size: 14px;
    font-weight: 700;
    padding: 6px 14px;
    border-radius: 999px;
    margin-bottom: 16px;
}

.tw-hero-title {
    margin: 0 0 16px 0;
    font-size: 46px;
    line-height: 1.12;
    font-weight: 800;
    letter-spacing: -0.8px;
    color: #1F1A17;
}

@media (max-width: 900px) {
    .tw-hero-title {
        font-size: 32px;
    }
}

.tw-hero-sub {
    margin: 0 0 28px 0;
    font-size: 19px;
    line-height: 1.6;
    color: #574F49;
    max-width: 620px;
}

.tw-cta-row {
    display: flex;
    flex-wrap: wrap;
    gap: 14px;
    align-items: center;
}

.tw-btn-primary {
    display: inline-block;
    background: #115E59;
    color: #FFFDF9 !important;
    text-decoration: none !important;
    font-size: 18px;
    font-weight: 700;
    padding: 15px 26px;
    border-radius: 12px;
    box-shadow: 0 4px 14px rgba(17, 94, 89, 0.22);
    transition: transform 0.18s ease, background-color 0.18s ease, box-shadow 0.18s ease;
}

.tw-btn-primary:hover {
    background: #0D4A46;
    transform: translateY(-1px);
}

.tw-btn-urgent {
    display: inline-block;
    background: #FFFDF9;
    color: #B91C1C !important;
    border: 2px solid #F3B6B1;
    text-decoration: none !important;
    font-size: 18px;
    font-weight: 700;
    padding: 13px 24px;
    border-radius: 12px;
    transition: transform 0.18s ease, background-color 0.18s ease, border-color 0.18s ease;
}

.tw-btn-urgent:hover {
    background: #FEF2F2;
    border-color: #B91C1C;
    transform: translateY(-1px);
}

.tw-preview-card {
    background: #1E1916;
    color: #FAF6F0;
    border: 1px solid #352D28;
    border-radius: 20px;
    padding: 28px;
    box-shadow: 0 18px 38px rgba(31, 26, 23, 0.16);
}

.tw-preview-label {
    font-size: 13px;
    text-transform: uppercase;
    letter-spacing: 1px;
    color: #C7BCB0;
    font-weight: 700;
    margin-bottom: 14px;
}

.tw-level-row {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 12px 16px;
    border-radius: 12px;
    margin-bottom: 10px;
    font-size: 16px;
    font-weight: 700;
}

.tw-level-safe { background: rgba(22, 163, 74, 0.18); color: #A7F3D0; border: 1px solid rgba(52, 211, 153, 0.35); }
.tw-level-warn { background: rgba(217, 119, 6, 0.22); color: #FDE68A; border: 1px solid rgba(251, 191, 36, 0.40); }
.tw-level-danger { background: rgba(220, 38, 38, 0.24); color: #FECACA; border: 1px solid rgba(248, 113, 113, 0.45); }

.tw-preview-helpline {
    margin-top: 16px;
    padding-top: 14px;
    border-top: 1px solid rgba(250, 246, 240, 0.14);
    font-size: 15px;
    color: #EAE0D5;
    line-height: 1.55;
}

.tw-section-title {
    margin: 8px 0 16px 0;
    font-size: 24px;
    font-weight: 800;
    color: #1F1A17;
}

.tw-cards-grid {
    display: grid;
    grid-template-columns: repeat(4, minmax(0, 1fr));
    gap: 18px;
    margin-bottom: 24px;
}

@media (max-width: 1050px) {
    .tw-cards-grid {
        grid-template-columns: repeat(2, minmax(0, 1fr));
    }
}

@media (max-width: 620px) {
    .tw-cards-grid {
        grid-template-columns: 1fr;
    }
}

.tw-feature-card {
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    background: #FFFDF9;
    border: 1.5px solid #E6DDD0;
    border-radius: 18px;
    padding: 24px;
    text-decoration: none !important;
    color: #1F1A17 !important;
    transition: transform 0.2s cubic-bezier(0.22, 1, 0.36, 1),
                border-color 0.2s ease,
                box-shadow 0.2s ease;
}

.tw-feature-card:hover {
    border-color: #115E59;
    transform: translateY(-2px);
    box-shadow: 0 10px 24px rgba(31, 26, 23, 0.08);
}

.tw-feature-tag {
    display: inline-block;
    width: fit-content;
    font-size: 13px;
    font-weight: 700;
    color: #92400E;
    background: #FEF3C7;
    padding: 4px 10px;
    border-radius: 999px;
    margin-bottom: 12px;
}

.tw-feature-card h3 {
    margin: 0 0 8px 0;
    font-size: 20px;
    font-weight: 800;
    color: #1F1A17;
}

.tw-feature-card p {
    margin: 0 0 18px 0;
    font-size: 16px;
    line-height: 1.55;
    color: #574F49;
}

.tw-feature-link {
    font-size: 16px;
    font-weight: 700;
    color: #115E59;
}

.tw-trust-strip {
    background: #F4ECE0;
    border: 1px solid #E3D6C3;
    border-radius: 14px;
    padding: 18px 24px;
    display: flex;
    flex-wrap: wrap;
    gap: 16px;
    justify-content: space-between;
    align-items: center;
    font-size: 16px;
    color: #443C36;
}

/* Sub-page header */
.ss-page-header {
    background: linear-gradient(135deg, #F6EFE4 0%, #EFE4D4 100%);
    border: 1px solid #DFD2BF;
    border-radius: 18px;
    padding: 18px 24px;
    margin-bottom: 16px;
    display: flex;
    flex-wrap: wrap;
    justify-content: space-between;
    align-items: center;
    gap: 12px;
    animation: ssFadeIn 0.22s ease-out;
}

.ss-page-brand {
    display: flex;
    align-items: center;
    gap: 14px;
}

.ss-page-header h1 {
    margin: 0 0 4px 0;
    font-size: 26px;
    font-weight: 800;
    color: #1F1A17;
}

.ss-page-header p {
    margin: 0;
    font-size: 16px;
    color: #574F49;
}

.ss-back-link {
    display: inline-block;
    background: #FFFDF9;
    border: 1.5px solid #D6C9B8;
    color: #1F1A17 !important;
    text-decoration: none !important;
    font-size: 15px;
    font-weight: 700;
    padding: 9px 16px;
    border-radius: 10px;
    transition: transform 0.18s ease, border-color 0.18s ease, color 0.18s ease;
}

.ss-back-link:hover {
    border-color: #115E59;
    color: #115E59 !important;
    transform: translateY(-1px);
}

.ss-hero {
    background: linear-gradient(135deg, #1E1916 0%, #115E59 100%);
    color: #FAF6F0;
    padding: 24px 28px;
    border-radius: 16px;
    margin-bottom: 14px;
}

.ss-hero h1 {
    margin: 0 0 8px 0;
    font-size: 30px;
    font-weight: 800;
    color: #FAF6F0;
}

.ss-hero p {
    margin: 0;
    font-size: 18px;
    color: #EAE0D5;
}

.ss-card {
    background: #FFFDF9;
    border: 1px solid #E6DDD0;
    border-radius: 14px;
    padding: 20px 22px;
    margin-bottom: 14px;
    box-shadow: 0 2px 10px rgba(31, 26, 23, 0.04);
    color: #1F1A17;
    animation: ssResultGlide 0.24s ease-out;
}

.ss-card h3 {
    margin: 0 0 10px 0;
    font-size: 20px;
    font-weight: 700;
    color: #1F1A17;
}

.ss-card p, .ss-card li {
    font-size: 17px;
    line-height: 1.6;
    color: #2D2622;
}

.ss-risk-banner {
    border-radius: 16px;
    padding: 22px 24px;
    margin-bottom: 14px;
    border-width: 2.5px;
    border-style: solid;
    animation: ssResultGlide 0.22s ease-out;
}

.ss-risk-top {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 10px;
    margin-bottom: 10px;
}

.ss-risk-badge {
    display: inline-block;
    padding: 6px 16px;
    border-radius: 999px;
    font-size: 18px;
    font-weight: 800;
    letter-spacing: 0.4px;
    color: #FFFFFF;
}

.ss-confidence-badge {
    display: inline-block;
    padding: 5px 12px;
    border-radius: 999px;
    font-size: 14px;
    font-weight: 700;
    background: #FFFDF9;
    border: 1px solid #D6C9B8;
    color: #443C36;
}

.ss-scam-type {
    font-size: 16px;
    font-weight: 700;
    color: #443C36;
}

.ss-headline {
    margin: 6px 0 0 0;
    font-size: 22px;
    font-weight: 800;
    line-height: 1.35;
}

.ss-avoid-card {
    background: #FFF7ED;
    border: 1.5px solid #FDBA74;
    border-radius: 14px;
    padding: 18px 22px;
    margin-bottom: 14px;
    animation: ssResultGlide 0.26s ease-out;
}

.ss-avoid-card h3 {
    margin: 0 0 10px 0;
    font-size: 20px;
    font-weight: 800;
    color: #9A3412;
}

.ss-avoid-card li {
    font-size: 17px;
    line-height: 1.6;
    color: #7C2D12;
    font-weight: 600;
    margin-bottom: 6px;
}

.ss-steps-card {
    background: #F2F7F5;
    border: 1.5px solid #B7D7CE;
    border-radius: 14px;
    padding: 18px 22px;
    margin-bottom: 14px;
    animation: ssResultGlide 0.28s ease-out;
}

.ss-steps-card h3 {
    margin: 0 0 10px 0;
    font-size: 20px;
    font-weight: 800;
    color: #115E59;
}

.ss-steps-card li {
    font-size: 17px;
    line-height: 1.65;
    color: #1F1A17;
    margin-bottom: 8px;
}

.ss-help-footer {
    background: #F4ECE0;
    border: 1px solid #DFD2BF;
    border-radius: 14px;
    padding: 16px 20px;
    font-size: 16px;
    line-height: 1.6;
    color: #3D332B;
    animation: ssResultGlide 0.30s ease-out;
}

.ss-extracted-box {
    background: #FAF6F0;
    border: 1px dashed #B8AA98;
    border-radius: 12px;
    padding: 14px 18px;
    margin-bottom: 14px;
    font-size: 15px;
    line-height: 1.5;
    color: #443C36;
    white-space: pre-wrap;
}

.ss-call-log {
    background: #FAF6F0;
    border: 1px solid #DFD2BF;
    border-radius: 12px;
    padding: 14px 18px;
    margin-top: 12px;
    font-size: 15px;
    line-height: 1.55;
    color: #443C36;
}

.ss-primary-btn button {
    font-size: 18px !important;
    font-weight: 700 !important;
    min-height: 52px !important;
    border-radius: 12px !important;
    transition: transform 0.18s ease, box-shadow 0.18s ease !important;
}

.ss-example-btn button {
    font-size: 15px !important;
    font-weight: 600 !important;
    min-height: 48px !important;
    border-radius: 10px !important;
    background: #FFFDF9 !important;
    border: 1.5px solid #E2D7C7 !important;
    color: #1F1A17 !important;
    transition: transform 0.18s ease, border-color 0.18s ease, background-color 0.18s ease !important;
}

.ss-example-btn button:hover {
    border-color: #115E59 !important;
    background: #F4EFE6 !important;
}
"""


def _chick_logo_svg(size: int = 44) -> str:
    """Inline vector ScamShield Chick + Shield logo."""
    return f"""
    <svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 120 120" fill="none" role="img" aria-label="ScamShield Chick Logo" style="flex-shrink:0;">
      <path d="M60 8L104 24V58C104 85.5 85.2 104.6 60 113C34.8 104.6 16 85.5 16 58V24L60 8Z" fill="#115E59"/>
      <path d="M60 15L97 28.5V57.5C97 80.5 81.2 96.8 60 104.5C38.8 96.8 23 80.5 23 57.5V28.5L60 15Z" fill="#FAF3E6"/>
      <path d="M58 29C56 23 62 21 63 26C66 23 70 26 66 31" stroke="#D97706" stroke-width="3.5" stroke-linecap="round" stroke-linejoin="round"/>
      <circle cx="60" cy="61" r="24" fill="#F59E0B"/>
      <ellipse cx="60" cy="69" rx="15" ry="12" fill="#FCD34D"/>
      <path d="M36 60C33 67 36 74 42 74C41 68 41 62 36 60Z" fill="#D97706"/>
      <path d="M84 60C87 67 84 74 78 74C79 68 79 62 84 60Z" fill="#D97706"/>
      <circle cx="51" cy="54" r="3.4" fill="#1F1A17"/>
      <circle cx="69" cy="54" r="3.4" fill="#1F1A17"/>
      <circle cx="52.1" cy="52.8" r="1.1" fill="#FFFDF9"/>
      <circle cx="70.1" cy="52.8" r="1.1" fill="#FFFDF9"/>
      <circle cx="44.5" cy="59.5" r="3" fill="#FB923C" opacity="0.55"/>
      <circle cx="75.5" cy="59.5" r="3" fill="#FB923C" opacity="0.55"/>
      <path d="M55.5 58.5L60 64.5L64.5 58.5C62.5 56.8 57.5 56.8 55.5 58.5Z" fill="#EA580C"/>
    </svg>
    """


_RISK_STYLES: dict[RiskLevel, dict[str, str]] = {
    "HIGH DANGER": {
        "bg": "#FEF2F2",
        "border": "#DC2626",
        "badge_bg": "#DC2626",
        "text": "#7F1D1D",
        "icon": "🛑",
        "label_en": "HIGH DANGER",
        "label_hi": "बड़ा खतरा (HIGH DANGER)",
    },
    "SUSPICIOUS": {
        "bg": "#FFFBEB",
        "border": "#D97706",
        "badge_bg": "#D97706",
        "text": "#78350F",
        "icon": "⚠️",
        "label_en": "SUSPICIOUS",
        "label_hi": "संदिग्ध / सावधान (SUSPICIOUS)",
    },
    "SAFE": {
        "bg": "#F0FDF4",
        "border": "#16A34A",
        "badge_bg": "#16A34A",
        "text": "#14532D",
        "icon": "✅",
        "label_en": "SAFE",
        "label_hi": "सुरक्षित (SAFE)",
    },
}


def _esc(value: str) -> str:
    return html.escape(value or "", quote=True)


def _confidence_label(confidence: str, lang: str) -> str:
    if lang == "Hindi":
        mapping = {"High": "उच्च (High)", "Medium": "मध्यम (Medium)", "Low": "कम (Low)"}
        return f"भरोसा: {mapping.get(confidence, confidence)}"
    return f"Confidence: {confidence}"


def render_home_page_html() -> str:
    """Render a warm, full-screen Twilio-inspired Home page linking to each feature page."""
    logo = _chick_logo_svg(50)
    return f"""
    <div class="tw-home-wrap">
        <div class="tw-hero">
            <div>
                <div class="tw-brand-row">
                    {logo}
                    <span class="tw-brand-name">ScamShield</span>
                    <span class="tw-brand-tag">Fraud Shield India</span>
                </div>
                <div class="tw-eyebrow">Simple English &amp; हिंदी • Built for Calm Decisions</div>
                <h1 class="tw-hero-title">Stop Scammers Before You Lose Money.</h1>
                <p class="tw-hero-sub">
                    Take a deep breath. Check any suspicious WhatsApp message, bank KYC link,
                    screenshot, or scary phone call in seconds — explained in calm, everyday words.
                </p>
                <div class="tw-cta-row">
                    <a class="tw-btn-primary" href="check">Check a Message or Link →</a>
                    <a class="tw-btn-urgent" href="live-call">On a Scary Call? Live Help</a>
                </div>
            </div>

            <div class="tw-preview-card">
                <div class="tw-preview-label">Clear Guidance in 3 Levels</div>
                <div class="tw-level-row tw-level-safe">
                    <span>✅ SAFE</span>
                    <span>No scam signs found</span>
                </div>
                <div class="tw-level-row tw-level-warn">
                    <span>⚠️ SUSPICIOUS</span>
                    <span>Pause &amp; verify first</span>
                </div>
                <div class="tw-level-row tw-level-danger">
                    <span>🛑 HIGH DANGER</span>
                    <span>Stop — Do not pay or share OTP</span>
                </div>
                <div class="tw-preview-helpline">
                    <strong>India Cyber Fraud Helpline:</strong> Call <strong>1930</strong><br>
                    Report online at <strong>cybercrime.gov.in</strong>
                </div>
            </div>
        </div>

        <h2 class="tw-section-title">Choose what you need</h2>
        <div class="tw-cards-grid">
            <a class="tw-feature-card" href="check">
                <div>
                    <span class="tw-feature-tag">Text &amp; Links</span>
                    <h3>Check Message or Link</h3>
                    <p>Paste any WhatsApp message, SMS, call script, or suspicious website link.</p>
                </div>
                <span class="tw-feature-link">Open Message Checker →</span>
            </a>

            <a class="tw-feature-card" href="screenshot">
                <div>
                    <span class="tw-feature-tag">Image Scan</span>
                    <h3>Check a Screenshot</h3>
                    <p>Upload a photo of a chat, SMS, or payment screen. ScamShield reads it for you.</p>
                </div>
                <span class="tw-feature-link">Upload Screenshot →</span>
            </a>

            <a class="tw-feature-card" href="live-call">
                <div>
                    <span class="tw-feature-tag">Real-Time Help</span>
                    <h3>Live Call Guardian</h3>
                    <p>Someone pressuring you right now? Paste what they say and get 3-second advice.</p>
                </div>
                <span class="tw-feature-link">Open Live Call Help →</span>
            </a>

            <a class="tw-feature-card" href="examples">
                <div>
                    <span class="tw-feature-tag">Try Scenarios</span>
                    <h3>6 Real Scam Examples</h3>
                    <p>Test Digital Arrest, Fake Bank KYC, Courier, Job, Cloned Voice &amp; Investment scams.</p>
                </div>
                <span class="tw-feature-link">Try Examples →</span>
            </a>
        </div>

        <div class="tw-trust-strip">
            <span><strong>Made for everyday people:</strong> Calm guidance for elderly parents, students, and families.</span>
            <span><strong>Emergency Help:</strong> Call <strong>1930</strong> • Report calls/SMS at <strong>sancharsaathi.gov.in</strong></span>
        </div>
    </div>
    """


def render_page_header(title: str, subtitle: str) -> str:
    """Render a clean, warm full-width header with the Chick logo and Home back button."""
    logo = _chick_logo_svg(40)
    return f"""
    <div class="ss-page-header">
        <div class="ss-page-brand">
            {logo}
            <div>
                <h1>{_esc(title)}</h1>
                <p>{_esc(subtitle)}</p>
            </div>
        </div>
        <a class="ss-back-link" href=".">← Back to Home</a>
    </div>
    """


def render_hero_html() -> str:
    """Render the calm, reassuring ScamShield header."""
    logo = _chick_logo_svg(44)
    return f"""
    <div class="ss-hero">
        <div style="display:flex; align-items:center; gap:12px;">
            {logo}
            <h1 style="margin:0;">ScamShield</h1>
        </div>
        <p style="margin-top:8px;">Take a deep breath. Paste any suspicious WhatsApp/SMS message, call script, link, or screenshot below.</p>
    </div>
    """


def render_placeholder_html(language: str = "English") -> str:
    """Render initial calm waiting card before an analysis runs."""
    lang = normalize_language(language)
    if lang == "Hindi":
        title = "जाँच के लिए तैयार"
        body = "यहाँ आपका परिणाम दिखेगा — खतरे का स्तर, सरल कारण, क्या न करें और तुरंत उठाने वाले कदम।"
    else:
        title = "Your Result Will Appear Here"
        body = (
            "You will see a clear color-coded Risk Level, a simple explanation, "
            "what NOT to do, step-by-step actions, and a message you can send to your family."
        )
    return f"""
    <div class="ss-card">
        <h3>{_esc(title)}</h3>
        <p>{_esc(body)}</p>
    </div>
    """


def render_message_banner(message: str, is_error: bool = True) -> str:
    """Render a calm, non-technical error or notice banner."""
    bg = "#FEF2F2" if is_error else "#FEF7EA"
    border = "#F87171" if is_error else "#E6B87A"
    color = "#991B1B" if is_error else "#78350F"
    icon = "⚠️" if is_error else "ℹ️"
    return f"""
    <div style="background:{bg}; border:2px solid {border}; border-radius:14px; padding:18px 22px; color:{color}; font-size:17px; line-height:1.5; font-weight:600;">
        {icon} {_esc(message)}
    </div>
    """


def _render_india_helpline(lang: str) -> str:
    if lang == "Hindi":
        return """
        <div class="ss-help-footer">
            <strong>तुरंत मदद (भारत):</strong><br>
            • अगर पैसे भेज दिए हैं या OTP बता दिया है, तो तुरंत <strong>1930</strong> पर कॉल करें (राष्ट्रीय साइबर हेल्पलाइन)।<br>
            • ऑनलाइन शिकायत करें: <strong>cybercrime.gov.in</strong><br>
            • फर्जी कॉल/मैसेज की रिपोर्ट करें: <strong>sancharsaathi.gov.in</strong> (Chakshu)
        </div>
        """
    return """
    <div class="ss-help-footer">
        <strong>Need Urgent Help in India?</strong><br>
        • If you already sent money or shared an OTP/PIN, call <strong>1930</strong> immediately (National Cyber Crime Helpline) and call your bank to freeze your account/UPI.<br>
        • Report cyber fraud online at <strong>cybercrime.gov.in</strong><br>
        • Report scam calls or SMS at <strong>sancharsaathi.gov.in</strong> (Chakshu Portal)
    </div>
    """


def render_scam_analysis(analysis: ScamAnalysis, language: str = "English") -> str:
    """Render the full structured ScamAnalysis as calm, accessible HTML."""
    lang = normalize_language(language)
    style = _RISK_STYLES.get(analysis.risk_level, _RISK_STYLES["SUSPICIOUS"])
    risk_text = style["label_hi"] if lang == "Hindi" else style["label_en"]
    conf_text = _confidence_label(analysis.confidence, lang)

    if lang == "Hindi":
        why_heading = "ऐसा क्यों लगता है (सरल भाषा में)"
        flags_heading = "मुख्य चेतावनी संकेत"
        avoid_heading = "अभी क्या बिल्कुल न करें"
        steps_heading = "अभी आपको तुरंत क्या करना चाहिए"
        extracted_heading = "स्क्रीनशॉट से पढ़ा गया टेक्स्ट"
    else:
        why_heading = "Why this looks like this (Simple Explanation)"
        flags_heading = "Warning Signs Found"
        avoid_heading = "What NOT To Do Right Now"
        steps_heading = "Exact Steps To Take Right Now"
        extracted_heading = "Text Read From Your Screenshot"

    extracted_block = ""
    if analysis.extracted_text and analysis.extracted_text.strip():
        extracted_block = f"""
        <div class="ss-extracted-box">
            <strong>{_esc(extracted_heading)}:</strong><br>{_esc(analysis.extracted_text.strip())}
        </div>
        """

    red_flags_html = "".join(f"<li>{_esc(item)}</li>" for item in analysis.red_flags)
    avoid_html = "".join(f"<li>✕ {_esc(item)}</li>" for item in analysis.what_not_to_do)
    steps_html = "".join(f"<li>{_esc(item)}</li>" for item in analysis.action_steps)

    return f"""
    <div class="ss-risk-banner" style="background:{style['bg']}; border-color:{style['border']}; color:{style['text']};">
        <div class="ss-risk-top">
            <span class="ss-risk-badge" style="background:{style['badge_bg']};">{style['icon']} {_esc(risk_text)}</span>
            <span class="ss-confidence-badge">{_esc(conf_text)}</span>
            <span class="ss-scam-type">{_esc(analysis.scam_type)}</span>
        </div>
        <p class="ss-headline" style="color:{style['text']};">{_esc(analysis.calm_headline)}</p>
    </div>

    {extracted_block}

    <div class="ss-card">
        <h3>{_esc(why_heading)}</h3>
        <p>{_esc(analysis.simple_explanation)}</p>
        <p style="font-weight:700; margin:12px 0 6px 0; color:#1F1A17;">{_esc(flags_heading)}:</p>
        <ul style="margin:0; padding-left:22px;">
            {red_flags_html}
        </ul>
    </div>

    <div class="ss-avoid-card">
        <h3>{_esc(avoid_heading)}</h3>
        <ul style="margin:0; padding-left:6px; list-style:none;">
            {avoid_html}
        </ul>
    </div>

    <div class="ss-steps-card">
        <h3>{_esc(steps_heading)}</h3>
        <ol style="margin:0; padding-left:24px;">
            {steps_html}
        </ol>
    </div>

    {_render_india_helpline(lang)}
    """


def render_live_call_advice(
    advice: LiveCallAdvice,
    history: list[str],
    language: str = "English",
) -> str:
    """Render ultra-short real-time guidance for Live Call Guardian mode."""
    lang = normalize_language(language)
    style = _RISK_STYLES.get(advice.risk_level, _RISK_STYLES["SUSPICIOUS"])
    risk_text = style["label_hi"] if lang == "Hindi" else style["label_en"]
    conf_text = _confidence_label(advice.confidence, lang)

    if lang == "Hindi":
        avoid_heading = "अभी यह न करें"
        next_heading = "तुरंत करें"
        log_heading = "कॉल पर अब तक क्या कहा गया"
    else:
        avoid_heading = "Do NOT Do This"
        next_heading = "Do This Right Now"
        log_heading = "What Caller Has Said So Far"

    avoid_html = "".join(f"<li>✕ {_esc(item)}</li>" for item in advice.what_not_to_do)
    next_html = "".join(f"<li>{_esc(item)}</li>" for item in advice.say_or_do_next)
    history_html = "".join(f"<li>{_esc(line)}</li>" for line in history)

    return f"""
    <div class="ss-risk-banner" style="background:{style['bg']}; border-color:{style['border']}; color:{style['text']};">
        <div class="ss-risk-top">
            <span class="ss-risk-badge" style="background:{style['badge_bg']};">{style['icon']} {_esc(risk_text)}</span>
            <span class="ss-confidence-badge">{_esc(conf_text)}</span>
        </div>
        <p class="ss-headline" style="color:{style['text']}; font-size:25px;">{_esc(advice.immediate_command)}</p>
        <p style="margin:10px 0 0 0; font-size:18px; line-height:1.5; color:{style['text']};">{_esc(advice.why_right_now)}</p>
    </div>

    <div class="ss-avoid-card">
        <h3>{_esc(avoid_heading)}</h3>
        <ul style="margin:0; padding-left:6px; list-style:none;">
            {avoid_html}
        </ul>
    </div>

    <div class="ss-steps-card">
        <h3>{_esc(next_heading)}</h3>
        <ol style="margin:0; padding-left:24px;">
            {next_html}
        </ol>
    </div>

    <div class="ss-call-log">
        <strong>{_esc(log_heading)}:</strong>
        <ol style="margin:8px 0 0 0; padding-left:22px;">
            {history_html}
        </ol>
    </div>
    """


def render_live_call_placeholder(language: str = "English") -> str:
    """Render initial calm waiting card for Live Call Guardian mode."""
    lang = normalize_language(language)
    if lang == "Hindi":
        title = "लाइव कॉल सहायता तैयार है"
        body = (
            "अगर आप अभी किसी डरावनी कॉल पर हैं, तो सामने वाला जो कह रहा है वह बाईं ओर लिखें। "
            "ScamShield आपको तुरंत 3 सेकंड में पढ़ने लायक सलाह देगा।"
        )
    else:
        title = "Live Call Guardian Ready"
        body = (
            "If you are on a scary call right now, type or paste what the caller just said. "
            "Keep adding new lines as they talk — ScamShield will tell you immediately if it is a trap."
        )
    return f"""
    <div class="ss-card">
        <h3>{_esc(title)}</h3>
        <p>{_esc(body)}</p>
    </div>
    """
