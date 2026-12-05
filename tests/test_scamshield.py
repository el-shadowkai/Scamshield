"""Automated tests for ScamShield."""

from __future__ import annotations

import os

import pytest
from PIL import Image, ImageDraw

from scamshield.analyzer import (
    EmptyInputError,
    LiveCallAdvice,
    MissingAPIKeyError,
    ScamAnalysis,
    analyze_live_call,
    analyze_submission,
)
from scamshield.examples import LIVE_CALL_QUICK_LINES, SCAM_EXAMPLES, get_example_text
from scamshield.prompts import build_language_instruction, normalize_language
from scamshield.ui import (
    render_home_page_html,
    render_live_call_advice,
    render_message_banner,
    render_page_header,
    render_placeholder_html,
    render_scam_analysis,
)


def test_examples_complete_and_unique() -> None:
    assert len(SCAM_EXAMPLES) == 6
    keys = [ex.key for ex in SCAM_EXAMPLES]
    assert len(set(keys)) == 6
    for ex in SCAM_EXAMPLES:
        assert ex.button_label.strip()
        assert len(ex.text.strip()) > 60
        assert get_example_text(ex.key) == ex.text
    assert get_example_text("nonexistent") == ""
    assert len(LIVE_CALL_QUICK_LINES) >= 3


def test_language_normalization_and_prompt() -> None:
    assert normalize_language("English") == "English"
    assert normalize_language(None) == "English"
    assert normalize_language("Hindi") == "Hindi"
    assert normalize_language("हिंदी (Hindi)") == "Hindi"
    assert "Devanagari" in build_language_instruction("हिंदी (Hindi)")
    assert "VERY SIMPLE" in build_language_instruction("English")


def test_render_scam_analysis_fields_and_xss_escaping() -> None:
    sample = ScamAnalysis(
        risk_level="HIGH DANGER",
        confidence="High",
        scam_type="Digital Arrest <script>alert(1)</script>",
        calm_headline="Hang up immediately.",
        simple_explanation="Real police never arrest you on video call.",
        red_flags=["They threatened arrest", "They asked for secrecy"],
        what_not_to_do=["Do NOT send money", "Do NOT share OTP"],
        action_steps=["Hang up now", "Call 1930"],
        family_message="Please call me, someone is trying to scare me on video.",
        extracted_text="<b>Fake Warrant</b>",
    )
    rendered = render_scam_analysis(sample, language="English")
    assert "HIGH DANGER" in rendered
    assert "Confidence: High" in rendered
    assert "Do NOT send money" in rendered
    assert "Call 1930" in rendered
    assert "&lt;script&gt;alert(1)&lt;/script&gt;" in rendered
    assert "<script>" not in rendered
    assert "&lt;b&gt;Fake Warrant&lt;/b&gt;" in rendered


def test_render_scam_analysis_hindi_and_safe() -> None:
    sample = ScamAnalysis(
        risk_level="SAFE",
        confidence="Medium",
        scam_type="सामान्य संदेश",
        calm_headline="यह संदेश सुरक्षित लगता है।",
        simple_explanation="इसमें पैसे या ओटीपी नहीं मांगा गया है।",
        red_flags=["कोई दबाव नहीं है"],
        what_not_to_do=["अनजान लिंक न खोलें"],
        action_steps=["फिर भी सावधान रहें"],
        family_message="मैंने यह संदेश जांच लिया है, सब ठीक है।",
    )
    rendered = render_scam_analysis(sample, language="हिंदी (Hindi)")
    assert "सुरक्षित (SAFE)" in rendered
    assert "भरोसा: मध्यम (Medium)" in rendered
    assert "यह संदेश सुरक्षित लगता है।" in rendered


def test_render_live_call_advice_escaping() -> None:
    advice = LiveCallAdvice(
        risk_level="HIGH DANGER",
        confidence="High",
        immediate_command="HANG UP NOW — FAKE POLICE SCAM",
        why_right_now="They are using fear to make you pay.",
        what_not_to_do=["Do NOT stay on video", "Do NOT share OTP"],
        say_or_do_next=["End the call now", "Call your son or 1930"],
        family_message="Help, someone is threatening me on a fake police call.",
    )
    rendered = render_live_call_advice(
        advice,
        history=["<img src=x onerror=alert(1)>", "He asked for ₹50,000"],
        language="English",
    )
    assert "HANG UP NOW" in rendered
    assert "&lt;img src=x onerror=alert(1)&gt;" in rendered
    assert "<img" not in rendered
    assert "Do NOT stay on video" in rendered


def test_empty_input_and_missing_api_key_guards(monkeypatch: pytest.MonkeyPatch) -> None:
    with pytest.raises(EmptyInputError):
        analyze_submission("   ", image=None)

    with pytest.raises(EmptyInputError):
        analyze_live_call("   ", history=[])

    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    # Prevent reading local .env during this unit test
    monkeypatch.setattr("scamshield.analyzer.load_dotenv", lambda **kwargs: False)
    with pytest.raises(MissingAPIKeyError):
        analyze_submission("Suspicious link http://fake-kyc.xyz", api_key="")

    with pytest.raises(MissingAPIKeyError):
        analyze_live_call("He wants my OTP", api_key="")


def test_placeholder_and_error_banners() -> None:
    assert "Your Result Will Appear Here" in render_placeholder_html("English")
    assert "जाँच के लिए तैयार" in render_placeholder_html("Hindi")
    err = render_message_banner("Something <bad> happened", is_error=True)
    assert "&lt;bad&gt;" in err


def test_app_builds_and_handlers_work(monkeypatch: pytest.MonkeyPatch) -> None:
    import app as scam_app

    demo = scam_app.build_app()
    assert demo is not None

    # Empty input returns calm info banner without calling Gemini
    html_empty, box_empty = scam_app.handle_check_submission("   ", None, "English")
    assert "Please paste a message" in html_empty
    assert box_empty["visible"] is False

    # Mocked successful check returns rendered analysis + visible copyable family message
    fake_analysis = ScamAnalysis(
        risk_level="HIGH DANGER",
        confidence="High",
        scam_type="Fake Police / Digital Arrest",
        calm_headline="Hang up immediately.",
        simple_explanation="Police never arrest on video call.",
        red_flags=["Asked for secrecy"],
        what_not_to_do=["Do NOT pay"],
        action_steps=["Hang up and call 1930"],
        family_message="Someone is trying a Digital Arrest scam on me.",
    )
    monkeypatch.setattr(scam_app, "analyze_submission", lambda **kwargs: fake_analysis)
    html_ok, box_ok = scam_app.handle_check_submission("test", None, "English")
    assert "HIGH DANGER" in html_ok
    assert box_ok["visible"] is True
    assert "Digital Arrest scam" in box_ok["value"]

    # Mocked Live Call Guardian handler updates state and clears input box
    fake_live = LiveCallAdvice(
        risk_level="HIGH DANGER",
        confidence="High",
        immediate_command="HANG UP NOW",
        why_right_now="Fake police pressure.",
        what_not_to_do=["Do NOT pay"],
        say_or_do_next=["End call now"],
        family_message="Please call me right now.",
    )
    monkeypatch.setattr(
        scam_app,
        "analyze_live_call",
        lambda **kwargs: (fake_live, ["He said he is CBI"]),
    )
    live_html, new_hist, cleared_input, live_box = scam_app.handle_live_call(
        "He said he is CBI", [], "English"
    )
    assert "HANG UP NOW" in live_html
    assert new_hist == ["He said he is CBI"]
    assert cleared_input == ""
    assert live_box["visible"] is True


def test_home_and_multipage_routes() -> None:
    import app as scam_app

    home_html = render_home_page_html()
    assert 'href="check"' in home_html
    assert 'href="screenshot"' in home_html
    assert 'href="live-call"' in home_html
    assert 'href="examples"' in home_html
    assert "ScamShield Chick Logo" in home_html

    header_html = render_page_header("Check Message", "Simple subtitle")
    assert 'href="."' in header_html
    assert "ScamShield Chick Logo" in header_html

    demo = scam_app.build_app()
    page_paths = {page[0] for page in demo.pages}
    assert {"", "check", "screenshot", "live-call", "examples"}.issubset(page_paths)


def _live_tests_enabled() -> bool:
    return os.getenv("RUN_LIVE_GEMINI_TESTS") == "1" and bool(
        os.getenv("GEMINI_API_KEY", "").strip()
    )


@pytest.mark.skipif(
    not _live_tests_enabled(),
    reason="Set RUN_LIVE_GEMINI_TESTS=1 and GEMINI_API_KEY to run live Gemini tests.",
)
def test_live_gemini_scam_and_safe_cases() -> None:
    # 1. Digital Arrest -> HIGH DANGER
    da = analyze_submission(get_example_text("digital_arrest"), language="English")
    assert da.risk_level == "HIGH DANGER"
    assert da.confidence in ("High", "Medium")
    assert len(da.what_not_to_do) >= 2
    assert len(da.action_steps) >= 2
    assert da.family_message.strip()

    # 2. Cloned Voice -> HIGH DANGER
    cv = analyze_submission(get_example_text("cloned_voice"), language="English")
    assert cv.risk_level == "HIGH DANGER"

    # 3. Safe everyday message -> SAFE
    safe = analyze_submission(
        "Hi Maa, I reached office safely. I will pick up groceries and be home by 7:30 PM.",
        language="English",
    )
    assert safe.risk_level == "SAFE"

    # 4. Hindi output
    hi = analyze_submission(get_example_text("fake_bank_kyc"), language="हिंदी (Hindi)")
    assert hi.risk_level == "HIGH DANGER"
    assert any("\u0900" <= ch <= "\u097f" for ch in hi.simple_explanation)

    # 5. Live Call Guardian
    advice, hist = analyze_live_call(
        "He says he is CBI officer and I must stay on WhatsApp video and pay ₹50,000.",
        history=[],
        language="English",
    )
    assert advice.risk_level == "HIGH DANGER"
    assert len(hist) == 1
    assert advice.immediate_command.strip()

    # 6. Screenshot Vision OCR + Analysis
    img = Image.new("RGB", (900, 320), color="white")
    draw = ImageDraw.Draw(img)
    draw.text(
        (25, 40),
        "URGENT SBI ALERT: Your KYC expired today!\n"
        "Account will close at 9 PM.\n"
        "Click now: http://sbi-kyc-update-24.xyz",
        fill="black",
    )
    vis = analyze_submission("", image=img, language="English")
    assert vis.risk_level in ("HIGH DANGER", "SUSPICIOUS")
    assert vis.extracted_text.strip()
