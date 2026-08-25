# -*- coding: utf-8 -*-
"""Chat front-end for Satsang Search."""
import html
import os
import re

# gradio_client 1.3 chokes on boolean JSON-schema nodes, which breaks gradio's
# own startup check. Python 3.9 pins us to gradio 4.x, so patch the helper.
import gradio_client.utils as _gcu

_get_type = _gcu.get_type
_json_to_py = _gcu._json_schema_to_python_type
_gcu.get_type = lambda s: _get_type(s) if isinstance(s, dict) else "Any"
_gcu._json_schema_to_python_type = (
    lambda s, d=None: _json_to_py(s, d) if isinstance(s, dict) else "Any")

import gradio as gr

from satsang import answer as A
from satsang.search import Corpus

_corpus = None


def corpus():
    global _corpus
    if _corpus is None:
        _corpus = Corpus()
    return _corpus


CSS = """
.gradio-container { max-width: 840px !important; margin: 0 auto !important; }
#hdr { text-align: center; padding: 16px 0 4px; }
#hdr h1 { font-size: 1.5rem; margin: 0; font-weight: 600; }
#hdr p { color: #8b93a1; font-size: .9rem; margin: 6px 0 0; }
details.src { margin-top: .6rem; border: 1px solid #d3d7de; border-radius: 10px; }
.dark details.src { border-color: #333a47; }
details.src > summary { cursor: pointer; padding: .5rem .75rem;
    font-size: .82rem; color: #7b828f; }
.srcitem { padding: .55rem .8rem; border-top: 1px solid #d3d7de; }
.dark .srcitem { border-top-color: #333a47; }
.srccite { font-size: .76rem; color: #5b5bd6; font-weight: 600; }
.srctext { font-size: .88rem; line-height: 1.6; }
.srcwarn { color: #b45309; font-size: .74rem; margin-top: .25rem; }
footer { display: none !important; }
"""


def sources_html(hits):
    if not hits:
        return ""
    out = ['<details class="src"><summary>સંદર્ભ · %d sources</summary>' % len(hits)]
    for h in hits:
        text = re.sub(r"\s+", " ", h["text"]).strip()
        warn = ""
        if h.get("unverified"):
            warn = ('<div class="srcwarn">auto-transcribed from audio, '
                    'may contain errors</div>')
        out.append('<div class="srcitem"><div class="srccite">%s</div>'
                   '<div class="srctext">%s</div>%s</div>'
                   % (html.escape(h["cite"]), html.escape(text), warn))
    out.append("</details>")
    return "".join(out)


def reply(message, history):
    q = (message or "").strip()
    if not q:
        return "Ask a question above."
    try:
        res = A.answer(corpus(), q, k=6)
    except Exception as exc:
        return "Something went wrong: %s" % type(exc).__name__

    text = res["answer"]
    if not text and res.get("rate_limited"):
        text = ("The free answer quota is full right now. The sources below are "
                "still the real passages for your question. Try again shortly "
                "for a written answer.")
    elif not text:
        text = "Search-only mode. The passages below are the sources."
    return text + sources_html(res["hits"])


demo = gr.ChatInterface(
    fn=reply,
    css=CSS,
    theme=gr.themes.Soft(primary_hue="indigo"),
    chatbot=gr.Chatbot(height=460, show_label=False, show_copy_button=True,
                       bubble_full_width=False, avatar_images=(None, None)),
    textbox=gr.Textbox(
        placeholder="અક્ષરબ્રહ્મ એટલે શું?     ·     What is the glory of a true sadhu?",
        container=False, scale=8),
    examples=["અક્ષરબ્રહ્મ એટલે શું?", "nishkapat bhav shu chhe",
              "What is the glory of a true sadhu?", "ભક્તિ કેવી રીતે કરવી?"],
    cache_examples=False,
    submit_btn="Ask",
    retry_btn=None, undo_btn=None, clear_btn="Clear",
)

if __name__ == "__main__":
    demo.queue(default_concurrency_limit=4).launch(
        server_name=os.environ.get("HOST", "127.0.0.1"),
        server_port=int(os.environ.get("PORT", 7860)),
        show_api=False, inbrowser=False)
