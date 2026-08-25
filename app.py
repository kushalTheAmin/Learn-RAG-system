# -*- coding: utf-8 -*-
"""Satsang Search — chat interface.

Deliberately plain: one column, one input, answers as chat turns with their
sources folded underneath.  Every answer carries its citations because the
system's whole promise is that you can check it rather than trust it.
"""
import html
import os
import re

# gradio_client 1.3 crashes on boolean JSON-schema nodes (`additionalProperties:
# false`), which gradio 4.44's Chatbot emits. That breaks gradio's own startup
# health check. Python 3.9 caps us at gradio 4.x, so patch the helper instead.
import gradio_client.utils as _gcu

_orig_get_type = _gcu.get_type
_orig_json_to_py = _gcu._json_schema_to_python_type


def _safe_get_type(schema):
    if not isinstance(schema, dict):
        return "Any"
    return _orig_get_type(schema)


def _safe_json_to_py(schema, defs=None):
    if not isinstance(schema, dict):
        return "Any"
    return _orig_json_to_py(schema, defs)


_gcu.get_type = _safe_get_type
_gcu._json_schema_to_python_type = _safe_json_to_py

import gradio as gr

from satsang import answer as A
from satsang.search import Corpus

CORPUS = None


def corpus():
    global CORPUS
    if CORPUS is None:
        CORPUS = Corpus()
    return CORPUS


CSS = """
:root { --sg-line:#e5e7eb; --sg-muted:#6b7280; --sg-accent:#4f46e5;
        --sg-card:#f9fafb; --sg-warn:#b45309; }
.dark { --sg-line:#2f3440; --sg-muted:#9aa3b2; --sg-card:#1a1e27; --sg-warn:#f0b323; }

.gradio-container { max-width: 820px !important; margin: 0 auto !important;
                    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI",
                    "Noto Sans Gujarati", "Gujarati Sangam MN", Roboto, sans-serif; }
#hdr { text-align:center; padding: 18px 0 2px; }
#hdr h1 { font-size: 1.45rem; font-weight: 650; margin:0; letter-spacing:-.01em; }
#hdr p  { color: var(--sg-muted); font-size:.9rem; margin:6px 0 0; }

#chat { border:none !important; box-shadow:none !important; }
#chat .message-wrap { gap: 6px !important; }
#chat .message { border-radius: 14px !important; font-size: 1rem; line-height:1.6; }

/* sources */
details.src { margin-top:.6rem; border:1px solid var(--sg-line); border-radius:10px;
              background: var(--sg-card); overflow:hidden; }
details.src > summary { cursor:pointer; padding:.5rem .75rem; font-size:.82rem;
              color:var(--sg-muted); list-style:none; user-select:none; }
details.src > summary::-webkit-details-marker { display:none; }
details.src > summary:hover { color: var(--sg-accent); }
.srcitem { padding:.55rem .8rem; border-top:1px solid var(--sg-line); }
.srccite { font-size:.76rem; color:var(--sg-accent); font-weight:600;
           letter-spacing:.01em; margin-bottom:.2rem; }
.srctext { font-size:.88rem; line-height:1.62; }
.srcwarn { color:var(--sg-warn); font-size:.74rem; margin-top:.25rem; }

#inputrow { gap:8px; align-items:stretch; margin-top:6px; }
#inputrow textarea { border-radius:12px !important; padding:12px 14px !important;
                     font-size:1rem !important; }
#inputrow button { border-radius:12px !important; font-size:1.15rem; font-weight:600; }
footer { display:none !important; }
"""


def render_sources(hits):
    if not hits:
        return ""
    parts = [f'<details class="src"><summary>સંદર્ભ · {len(hits)} sources</summary>']
    for h in hits:
        t = re.sub(r"\s+", " ", h["text"]).strip()
        warn = ('<div class="srcwarn">⚠ auto-transcribed from audio — may contain '
                'recognition errors</div>') if h.get("unverified") else ""
        parts.append(
            f'<div class="srcitem"><div class="srccite">{html.escape(h["cite"])}</div>'
            f'<div class="srctext">{html.escape(t)}</div>{warn}</div>')
    parts.append("</details>")
    return "".join(parts)


def respond(message, history):
    """History is gradio 4.x tuple format: [[user, assistant], ...]"""
    q = (message or "").strip()
    if not q:
        return history, ""
    history = (history or []) + [[q, None]]
    try:
        res = A.answer(corpus(), q, k=6)
    except Exception as e:
        history[-1][1] = f"_Something went wrong: {type(e).__name__}_"
        return history, ""
    text = res["answer"]
    if not text and res.get("rate_limited"):
        text = ("The free answer quota is momentarily full (20 requests/minute). "
                "The sources below are still the real passages for your question — "
                "try again in a minute for a written answer.")
    elif not text:
        text = "_Search-only mode._ The passages below are the sources for your question."
    elif res.get("cached"):
        text += "  \n<sub>from cache</sub>"
    history[-1][1] = text + render_sources(res["hits"])
    return history, ""


with gr.Blocks(css=CSS, theme=gr.themes.Soft(primary_hue="indigo"),
               title="Satsang Search") as demo:
    gr.HTML('<div id="hdr"><h1>સત્સંગ શોધ</h1>'
            '<p>Ask in Gujarati, English, or romanized Gujarati · '
            'every answer shows its sources</p></div>')
    chat = gr.Chatbot(elem_id="chat", height=470, show_label=False,
                      show_copy_button=True, bubble_full_width=False,
                      avatar_images=(None, None), sanitize_html=False)
    with gr.Row(elem_id="inputrow"):
        box = gr.Textbox(
            placeholder="અક્ષરબ્રહ્મ એટલે શું?    ·    What is the glory of a true sadhu?",
            show_label=False, lines=1, autofocus=True, container=False, scale=9)
        send = gr.Button("→", variant="primary", scale=1, min_width=54)
    gr.Examples(["અક્ષરબ્રહ્મ એટલે શું?", "nishkapat bhav shu chhe",
                 "What is the glory of a true sadhu?", "ભક્તિ કેવી રીતે કરવી?"],
                inputs=box, label="")
    box.submit(respond, [box, chat], [chat, box])
    send.click(respond, [box, chat], [chat, box])

if __name__ == "__main__":
    demo.queue(default_concurrency_limit=4).launch(
        server_name=os.environ.get("HOST", "127.0.0.1"),
        server_port=int(os.environ.get("PORT", 7860)),
        show_api=False, inbrowser=False)
