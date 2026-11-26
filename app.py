"""
CodeAlpha AI Task 1: Language Translation Tool.
A modern, responsive Streamlit application for real-time multilingual text translation,
copy-to-clipboard, audio pronunciation (TTS), and translation history tracking.
"""

import html
import json
from datetime import datetime

import streamlit as st
import streamlit.components.v1 as components

from translator import CODE_TO_LANGUAGE, LANGUAGES, text_to_speech, translate

# -----------------------------------------------------------------------------
# Page Configuration
# -----------------------------------------------------------------------------
st.set_page_config(
    page_title="Language Translation Tool | CodeAlpha",
    page_icon="🌐",
    layout="wide",
    initial_sidebar_state="expanded",
)

# -----------------------------------------------------------------------------
# Modern, Theme-Adaptive Custom CSS
# -----------------------------------------------------------------------------
st.markdown(
    """
    <style>
    /* Theme-adaptive result card */
    .result-box {
        background: rgba(31, 41, 55, 0.08);
        border: 1px solid rgba(156, 163, 175, 0.3);
        border-left: 5px solid #2563eb;
        padding: 16px 20px;
        border-radius: 10px;
        font-size: 1.15rem;
        line-height: 1.6;
        min-height: 180px;
        white-space: pre-wrap;
        word-break: break-word;
        box-shadow: 0 2px 6px rgba(0, 0, 0, 0.05);
        margin-bottom: 1rem;
        transition: all 0.2s ease;
    }
    .result-box:hover {
        border-color: rgba(37, 99, 235, 0.6);
    }
    .detected-badge {
        display: inline-block;
        background-color: rgba(37, 99, 235, 0.15);
        color: #2563eb;
        border: 1px solid rgba(37, 99, 235, 0.35);
        border-radius: 9999px;
        padding: 2px 10px;
        font-size: 0.8rem;
        font-weight: 600;
        margin-bottom: 0.5rem;
    }
    /* Button enhancements */
    div.stButton > button {
        border-radius: 8px;
        font-weight: 500;
        transition: all 0.2s ease;
    }
    div.stButton > button:hover {
        box-shadow: 0 2px 8px rgba(37, 99, 235, 0.25);
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# -----------------------------------------------------------------------------
# Session State Initialization
# -----------------------------------------------------------------------------
ss = st.session_state
ss.setdefault("src", "Auto Detect")
ss.setdefault("tgt", "Urdu")
ss.setdefault("result", "")
ss.setdefault("detected_src", "")
ss.setdefault("history", [])
ss.setdefault("audio_bytes", None)
ss.setdefault("audio_text_hash", "")

# -----------------------------------------------------------------------------
# Sidebar: Settings & History
# -----------------------------------------------------------------------------
with st.sidebar:
    st.markdown("### ⚙️ Engine Settings")
    engine = st.radio(
        "Translation Engine",
        ["Google Translate", "Microsoft Translator"],
        help="Google Translate works free with zero configuration. Microsoft requires Azure API credentials.",
    )

    ms_key, ms_region = "", ""
    if engine == "Microsoft Translator":
        ms_key = st.text_input("Microsoft Azure Key", type="password", placeholder="Enter Azure Translator key...")
        ms_region = st.text_input("Region", value="global", placeholder="e.g. eastus, global")
        if not ms_key.strip():
            st.info("ℹ️ No Azure key provided. Google Translate will be used automatically.")

    st.markdown("---")
    st.markdown("### 🕘 Translation History")
    if ss.history:
        for idx, h in enumerate(reversed(ss.history[-10:])):
            with st.expander(f"{h['src']} → {h['tgt']} ({h['time']})"):
                st.caption("Source Text:")
                st.write(h["input"])
                st.caption("Translated Text:")
                st.markdown(f"**{h['output']}**")
        if st.button("🗑️ Clear History", use_container_width=True):
            ss.history = []
            st.rerun()
    else:
        st.caption("No translations recorded yet in this session.")

# -----------------------------------------------------------------------------
# Header
# -----------------------------------------------------------------------------
st.title("🌐 Language Translation Tool")
st.caption("CodeAlpha AI Internship Project • Real-time Multilingual Translation with Audio Pronunciation")

# Language lists
target_names = [name for name in LANGUAGES if name != "Auto Detect"]


def handle_swap():
    """Swap source and target languages when source is not Auto Detect."""
    if ss.src != "Auto Detect":
        ss.src, ss.tgt = ss.tgt, ss.src
        if ss.result:
            current_input = ss.get("input_text", "")
            ss.input_text = ss.result
            ss.result = current_input
            ss.audio_bytes = None


# -----------------------------------------------------------------------------
# Language Selection Row
# -----------------------------------------------------------------------------
col_from, col_swap, col_to = st.columns([5, 1, 5])
with col_from:
    st.selectbox("From (Source Language)", list(LANGUAGES.keys()), key="src")

with col_swap:
    st.write("")
    st.write("")
    st.button(
        "⇄",
        on_click=handle_swap,
        help="Swap languages (Active when source is not Auto Detect)",
        use_container_width=True,
    )

with col_to:
    tgt_idx = target_names.index(ss.tgt) if ss.tgt in target_names else 0
    st.selectbox("To (Target Language)", target_names, key="tgt", index=tgt_idx)

# -----------------------------------------------------------------------------
# Input & Output Workspaces
# -----------------------------------------------------------------------------
left_col, right_col = st.columns(2)

with left_col:
    st.markdown("**Enter Text**")
    input_text = st.text_area(
        "Input text area",
        height=220,
        max_chars=5000,
        key="input_text",
        placeholder="Type or paste text to translate here...",
        label_visibility="collapsed",
    )
    col_char, col_clear = st.columns([3, 1])
    with col_char:
        st.caption(f"📝 {len(input_text)} / 5000 characters")
    with col_clear:
        if st.button("🧹 Clear", use_container_width=True):
            ss.input_text = ""
            ss.result = ""
            ss.detected_src = ""
            ss.audio_bytes = None
            st.rerun()

    translate_btn = st.button("🚀 Translate Now", type="primary", use_container_width=True)

# Translation Execution
if translate_btn:
    clean_input = input_text.strip()
    if not clean_input:
        st.warning("⚠️ Please enter some text to translate.")
    else:
        with st.spinner("Translating text..."):
            try:
                selected_engine = "Microsoft" if engine == "Microsoft Translator" and ms_key.strip() else "Google"
                translated_output, detected_code = translate(
                    text=clean_input,
                    source=LANGUAGES[ss.src],
                    target=LANGUAGES[ss.tgt],
                    engine=selected_engine,
                    ms_key=ms_key,
                    ms_region=ms_region,
                )

                ss.result = translated_output
                ss.audio_bytes = None  # Reset audio cache on new translation

                # Format detected language name if Auto Detect was used
                if detected_code:
                    detected_name = CODE_TO_LANGUAGE.get(detected_code.lower(), detected_code.upper())
                    ss.detected_src = detected_name
                else:
                    ss.detected_src = ""

                # Record in history
                timestamp = datetime.now().strftime("%H:%M")
                ss.history.append(
                    {
                        "src": ss.src if ss.src != "Auto Detect" else f"Auto ({ss.detected_src or 'Detected'})",
                        "tgt": ss.tgt,
                        "input": clean_input,
                        "output": translated_output,
                        "time": timestamp,
                    }
                )
            except requests.exceptions.ConnectionError:
                st.error("🌐 Network Connection Error: Unable to reach translation services. Please check your internet connection.")
            except requests.exceptions.Timeout:
                st.error("⏳ Translation Request Timed Out. Please try again.")
            except Exception as exc:
                st.error(f"❌ Translation Failed: {str(exc)}")

with right_col:
    st.markdown("**Translated Text**")

    # Display detected language badge if applicable
    if ss.src == "Auto Detect" and ss.detected_src:
        st.markdown(
            f"<div class='detected-badge'>🔍 Detected Language: {html.escape(ss.detected_src)}</div>",
            unsafe_allow_html=True,
        )

    # Render Result Card
    display_content = (
        html.escape(ss.result)
        if ss.result
        else "<span style='color: #9ca3af; font-style: italic;'>Translation result will appear here...</span>"
    )
    st.markdown(f"<div class='result-box'>{display_content}</div>", unsafe_allow_html=True)

    # Action Toolbar (Copy, Listen, Download)
    if ss.result:
        col_copy, col_listen = st.columns(2)

        # 1. Copy to Clipboard Button (Resilient JS with execCommand fallback)
        with col_copy:
            escaped_js_text = json.dumps(ss.result)
            components.html(
                f"""
                <div style="font-family: sans-serif;">
                    <button id="copy-btn" style="
                        width: 100%;
                        padding: 9px 12px;
                        border-radius: 8px;
                        border: 1px solid #cbd5e1;
                        background: #ffffff;
                        color: #1e293b;
                        font-weight: 600;
                        font-size: 14px;
                        cursor: pointer;
                        display: flex;
                        align-items: center;
                        justify-content: center;
                        gap: 6px;
                        box-shadow: 0 1px 3px rgba(0,0,0,0.1);
                        transition: all 0.2s ease;
                    ">📋 Copy to Clipboard</button>
                </div>
                <script>
                document.getElementById('copy-btn').onclick = function() {{
                    const text = {escaped_js_text};
                    function onCopied() {{
                        const btn = document.getElementById('copy-btn');
                        btn.innerHTML = '✅ Copied to Clipboard!';
                        btn.style.background = '#ecfdf5';
                        btn.style.color = '#059669';
                        btn.style.borderColor = '#10b981';
                        setTimeout(() => {{
                            btn.innerHTML = '📋 Copy to Clipboard';
                            btn.style.background = '#ffffff';
                            btn.style.color = '#1e293b';
                            btn.style.borderColor = '#cbd5e1';
                        }}, 2500);
                    }}

                    if (navigator.clipboard && window.isSecureContext) {{
                        navigator.clipboard.writeText(text).then(onCopied).catch(fallbackCopy);
                    }} else {{
                        fallbackCopy();
                    }}

                    function fallbackCopy() {{
                        const ta = document.createElement('textarea');
                        ta.value = text;
                        ta.style.position = 'fixed';
                        ta.style.opacity = '0';
                        document.body.appendChild(ta);
                        ta.focus();
                        ta.select();
                        try {{
                            document.execCommand('copy');
                            onCopied();
                        }} catch (err) {{
                            document.getElementById('copy-btn').innerHTML = '⚠️ Copy Failed';
                        }}
                        document.body.removeChild(ta);
                    }}
                }};
                </script>
                """,
                height=48,
            )

        # 2. Text-to-Speech (TTS) Button
        with col_listen:
            listen_clicked = st.button("🔊 Listen Pronunciation", use_container_width=True)

        # Generate Audio when Listen is clicked
        if listen_clicked:
            with st.spinner("Generating pronunciation audio..."):
                try:
                    target_code = LANGUAGES[ss.tgt]
                    ss.audio_bytes = text_to_speech(ss.result, target_code)
                except ValueError as ve:
                    st.warning(f"⚠️ {str(ve)}")
                except Exception as tts_err:
                    st.error(f"Text-to-speech error: {str(tts_err)}")

        # Render Audio Player if audio data is available
        if ss.audio_bytes:
            st.audio(ss.audio_bytes, format="audio/mp3")

        # 3. Download Transcript Button
        timestamp_str = datetime.now().strftime("%Y%m%d_%H%M%S")
        download_data = (
            f"--- Translation Record ---\n"
            f"Source Language: {ss.src}\n"
            f"Target Language: {ss.tgt}\n"
            f"Date/Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n"
            f"[Original Text]:\n{input_text.strip()}\n\n"
            f"[Translated Text]:\n{ss.result}\n"
        )
        st.download_button(
            label="⬇️ Download Translation (.txt)",
            data=download_data,
            file_name=f"translation_{ss.tgt}_{timestamp_str}.txt",
            mime="text/plain",
            use_container_width=True,
        )
