"""ScamShield — Full-screen, multi-page Gradio web application."""

from __future__ import annotations

from pathlib import Path
import os

import gradio as gr
from dotenv import load_dotenv
from PIL import Image

from scamshield.analyzer import (
    EmptyInputError,
    MissingAPIKeyError,
    ScamShieldError,
    analyze_live_call,
    analyze_submission,
)
from scamshield.examples import LIVE_CALL_QUICK_LINES, SCAM_EXAMPLES
from scamshield.ui import (
    CUSTOM_CSS,
    render_home_page_html,
    render_live_call_advice,
    render_live_call_placeholder,
    render_message_banner,
    render_page_header,
    render_placeholder_html,
    render_scam_analysis,
)

load_dotenv(override=False)


def handle_check_submission(
    text: str,
    image: Image.Image | None,
    language: str,
) -> tuple[str, dict]:
    """Run scam analysis on pasted text, link, transcript, and/or screenshot."""
    try:
        analysis = analyze_submission(text=text, image=image, language=language)
        html_out = render_scam_analysis(analysis, language=language)
        return html_out, gr.update(value=analysis.family_message, visible=True)
    except EmptyInputError as exc:
        return render_message_banner(str(exc), is_error=False), gr.update(value="", visible=False)
    except MissingAPIKeyError:
        msg = (
            "Gemini API key is not configured yet. Please add GEMINI_API_KEY in your "
            ".env file (or Hugging Face Space Secrets) and restart the app."
        )
        return render_message_banner(msg, is_error=True), gr.update(value="", visible=False)
    except ScamShieldError as exc:
        return render_message_banner(str(exc), is_error=True), gr.update(value="", visible=False)


def handle_clear_submission(language: str) -> tuple[str, None, str, dict]:
    """Reset message/screenshot inputs and output."""
    return "", None, render_placeholder_html(language), gr.update(value="", visible=False)


def handle_clear_message_only(language: str) -> tuple[str, str, dict]:
    """Reset message checker inputs and output."""
    return "", render_placeholder_html(language), gr.update(value="", visible=False)


def handle_clear_screenshot_only(language: str) -> tuple[None, str, dict]:
    """Reset screenshot checker inputs and output."""
    return None, render_placeholder_html(language), gr.update(value="", visible=False)


def handle_live_call(
    new_line: str,
    history: list[str] | None,
    language: str,
) -> tuple[str, list[str], str, dict]:
    """Analyze the latest caller statement in Live Call Guardian mode."""
    current_history = list(history or [])
    try:
        advice, updated_history = analyze_live_call(
            new_line=new_line,
            history=current_history,
            language=language,
        )
        html_out = render_live_call_advice(advice, updated_history, language=language)
        return (
            html_out,
            updated_history,
            "",
            gr.update(value=advice.family_message, visible=True),
        )
    except EmptyInputError as exc:
        return (
            render_message_banner(str(exc), is_error=False),
            current_history,
            new_line,
            gr.update(value="", visible=False),
        )
    except MissingAPIKeyError:
        msg = (
            "Gemini API key is not configured yet. Please add GEMINI_API_KEY in your "
            ".env file (or Hugging Face Space Secrets) and restart the app."
        )
        return (
            render_message_banner(msg, is_error=True),
            current_history,
            new_line,
            gr.update(value="", visible=False),
        )
    except ScamShieldError as exc:
        return (
            render_message_banner(str(exc), is_error=True),
            current_history,
            new_line,
            gr.update(value="", visible=False),
        )


def handle_reset_live_call(language: str) -> tuple[str, list[str], str, dict]:
    """Reset Live Call Guardian history and output."""
    return "", [], render_live_call_placeholder(language), gr.update(value="", visible=False)


def _language_toggle() -> gr.Radio:
    return gr.Radio(
        choices=["English", "हिंदी (Hindi)"],
        value="English",
        label="Language / भाषा",
        interactive=True,
    )


def _family_copy_box(label: str = "📩 Ready-to-Send Family Help Message (Click Copy to share on WhatsApp/SMS)") -> gr.Textbox:
    return gr.Textbox(
        label=label,
        lines=3,
        interactive=False,
        buttons=["copy"],
        visible=False,
    )


def build_app() -> gr.Blocks:
    """Construct and return the full-screen multipage ScamShield Gradio app."""
    # --------------------------------------------------------------------------
    # Page 1: Home (/) — Clean Twilio-inspired landing page
    # --------------------------------------------------------------------------
    with gr.Blocks(title="ScamShield — Stop AI Scams", fill_width=True) as demo:
        gr.Navbar(visible=True, main_page_name="🛡️ ScamShield")
        gr.HTML(render_home_page_html())

    # --------------------------------------------------------------------------
    # Page 2: Check Message / Link (/check)
    # --------------------------------------------------------------------------
    with demo.route("Check Message", "/check"):
        gr.HTML(
            render_page_header(
                "Check a Message, Call Script, or Link",
                "Paste any WhatsApp/SMS message or suspicious link below for an instant safety check.",
            )
        )
        msg_lang = _language_toggle()

        with gr.Row(equal_height=False):
            with gr.Column(scale=5):
                msg_input = gr.Textbox(
                    label="Paste suspicious message, call script, or link",
                    placeholder=(
                        "Paste here... Example: 'Your SBI KYC is suspended, click here...' or "
                        "'You are under Digital Arrest, do not tell your family...'"
                    ),
                    lines=10,
                    elem_classes=["ss-input-box"],
                )
                with gr.Row():
                    msg_check_btn = gr.Button(
                        "Check If This Is a Scam",
                        variant="primary",
                        elem_classes=["ss-primary-btn"],
                        scale=3,
                    )
                    msg_clear_btn = gr.Button("Clear", variant="secondary", scale=1)

            with gr.Column(scale=6):
                msg_result_html = gr.HTML(value=render_placeholder_html("English"))
                msg_family_box = _family_copy_box()

        msg_check_btn.click(
            fn=lambda text, lang: handle_check_submission(text, None, lang),
            inputs=[msg_input, msg_lang],
            outputs=[msg_result_html, msg_family_box],
        )
        msg_clear_btn.click(
            fn=handle_clear_message_only,
            inputs=[msg_lang],
            outputs=[msg_input, msg_result_html, msg_family_box],
        )

    # --------------------------------------------------------------------------
    # Page 3: Check Screenshot (/screenshot)
    # --------------------------------------------------------------------------
    with demo.route("Check Screenshot", "/screenshot"):
        gr.HTML(
            render_page_header(
                "Check a Screenshot",
                "Upload or paste a screenshot of WhatsApp, SMS, or a payment screen. ScamShield reads and checks it.",
            )
        )
        shot_lang = _language_toggle()

        with gr.Row(equal_height=False):
            with gr.Column(scale=5):
                shot_input = gr.Image(
                    label="Upload or Paste Screenshot",
                    type="pil",
                    sources=["upload", "clipboard"],
                    height=340,
                )
                with gr.Row():
                    shot_check_btn = gr.Button(
                        "Scan Screenshot",
                        variant="primary",
                        elem_classes=["ss-primary-btn"],
                        scale=3,
                    )
                    shot_clear_btn = gr.Button("Clear", variant="secondary", scale=1)

            with gr.Column(scale=6):
                shot_result_html = gr.HTML(value=render_placeholder_html("English"))
                shot_family_box = _family_copy_box()

        shot_check_btn.click(
            fn=lambda image, lang: handle_check_submission("", image, lang),
            inputs=[shot_input, shot_lang],
            outputs=[shot_result_html, shot_family_box],
        )
        shot_clear_btn.click(
            fn=handle_clear_screenshot_only,
            inputs=[shot_lang],
            outputs=[shot_input, shot_result_html, shot_family_box],
        )

    # --------------------------------------------------------------------------
    # Page 4: Live Call Help (/live-call)
    # --------------------------------------------------------------------------
    with demo.route("Live Call Help", "/live-call"):
        gr.HTML(
            render_page_header(
                "Live Call Guardian",
                "On a scary call right now? Keep typing what the caller says for instant 3-second advice.",
            )
        )
        live_lang = _language_toggle()
        call_history_state = gr.State([])

        with gr.Row(equal_height=False):
            with gr.Column(scale=5):
                live_input = gr.Textbox(
                    label="What did the caller just say?",
                    placeholder=(
                        "Example: 'He says he is from Mumbai Police and told me not to "
                        "hang up or tell my family...'"
                    ),
                    lines=4,
                    elem_classes=["ss-input-box"],
                )
                with gr.Row():
                    live_btn = gr.Button(
                        "Get Instant Call Advice",
                        variant="primary",
                        elem_classes=["ss-primary-btn"],
                        scale=3,
                    )
                    reset_call_btn = gr.Button("Start New Call", variant="secondary", scale=1)

                gr.Markdown("**Quick Demo Lines (click a line, then click Get Instant Call Advice):**")
                for label, line_text in LIVE_CALL_QUICK_LINES:
                    q_btn = gr.Button(label, elem_classes=["ss-example-btn"])
                    q_btn.click(
                        fn=lambda val=line_text: val,
                        inputs=None,
                        outputs=[live_input],
                    )

            with gr.Column(scale=6):
                live_result_html = gr.HTML(value=render_live_call_placeholder("English"))
                live_family_box = _family_copy_box(
                    label="📩 Quick SOS Message for Family (Click Copy)"
                )

        live_btn.click(
            fn=handle_live_call,
            inputs=[live_input, call_history_state, live_lang],
            outputs=[live_result_html, call_history_state, live_input, live_family_box],
        )
        reset_call_btn.click(
            fn=handle_reset_live_call,
            inputs=[live_lang],
            outputs=[live_input, call_history_state, live_result_html, live_family_box],
        )

    # --------------------------------------------------------------------------
    # Page 5: 6 Realistic Indian Scam Examples (/examples)
    # --------------------------------------------------------------------------
    with demo.route("Scam Examples", "/examples"):
        gr.HTML(
            render_page_header(
                "6 Realistic Indian Scam Examples",
                "Click any scenario to load it, then click Analyze Example to see how ScamShield responds.",
            )
        )
        ex_lang = _language_toggle()

        with gr.Row():
            ex_buttons_top = [
                (ex, gr.Button(ex.button_label, elem_classes=["ss-example-btn"]))
                for ex in SCAM_EXAMPLES[:3]
            ]
        with gr.Row():
            ex_buttons_bottom = [
                (ex, gr.Button(ex.button_label, elem_classes=["ss-example-btn"]))
                for ex in SCAM_EXAMPLES[3:]
            ]

        with gr.Row(equal_height=False):
            with gr.Column(scale=5):
                ex_input = gr.Textbox(
                    label="Selected Example Text (you can also edit it)",
                    value=SCAM_EXAMPLES[0].text,
                    lines=10,
                    elem_classes=["ss-input-box"],
                )
                with gr.Row():
                    ex_check_btn = gr.Button(
                        "Analyze This Example",
                        variant="primary",
                        elem_classes=["ss-primary-btn"],
                        scale=3,
                    )
                    ex_clear_btn = gr.Button("Clear", variant="secondary", scale=1)

            with gr.Column(scale=6):
                ex_result_html = gr.HTML(value=render_placeholder_html("English"))
                ex_family_box = _family_copy_box()

        for ex, btn in ex_buttons_top + ex_buttons_bottom:
            btn.click(
                fn=lambda val=ex.text: val,
                inputs=None,
                outputs=[ex_input],
            )

        ex_check_btn.click(
            fn=lambda text, lang: handle_check_submission(text, None, lang),
            inputs=[ex_input, ex_lang],
            outputs=[ex_result_html, ex_family_box],
        )
        ex_clear_btn.click(
            fn=handle_clear_message_only,
            inputs=[ex_lang],
            outputs=[ex_input, ex_result_html, ex_family_box],
        )

    return demo


def main() -> None:
    """Launch the ScamShield web app."""
    demo = build_app()
    port = int(os.getenv("PORT") or os.getenv("GRADIO_SERVER_PORT") or "7860")
    server_name = os.getenv(
        "GRADIO_SERVER_NAME",
        "0.0.0.0" if os.getenv("PORT") else "127.0.0.1",
    )
    logo_path = Path(__file__).resolve().parent / "assets" / "scamshield-logo.svg"
    demo.launch(
        server_name=server_name,
        server_port=port,
        favicon_path=str(logo_path) if logo_path.exists() else None,
        css=CUSTOM_CSS,
        theme=gr.themes.Soft(primary_hue="teal", secondary_hue="stone"),
    )


if __name__ == "__main__":
    main()
