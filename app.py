"""Streamlit user interface for the Mini Lexical Analyzer."""

from __future__ import annotations

from collections import Counter
from pathlib import Path

import pandas as pd
import streamlit as st

from lexer import errors_as_dicts, tokenize, tokens_as_dicts


PROJECT_DIR = Path(__file__).resolve().parent
SAMPLES_DIR = PROJECT_DIR / "samples"

st.set_page_config(
    page_title="Mini Lexical Analyzer",
    page_icon="🔎",
    layout="wide",
)

st.markdown(
    """
    <style>
    :root { color-scheme: light; }
    html, body, [class*="css"] { color: #17365d; }
    .stApp { background: #f5f8fc; color: #17365d; }
    .block-container {
        max-width: 1180px;
        padding-top: 2rem;
        padding-bottom: 3rem;
    }
    h1, h2, h3 {
        color: #17365d !important;
        line-height: 1.25;
    }
    p, label, span, li {
        color: #2f4055;
    }
    [data-testid="stCaptionContainer"] p {
        color: #5d6d7e;
    }
    [data-testid="stTextArea"] textarea {
        background: #ffffff !important;
        color: #1f2937 !important;
        border: 1px solid #cbd8e6;
    }
    [data-testid="stSelectbox"] > div > div {
        background: #ffffff;
        border: 1px solid #cbd8e6;
    }
    div[data-testid="stMetric"] {
        background: #ffffff; border: 1px solid #dce6f1;
        padding: 14px; border-radius: 10px;
        min-height: 112px;
        overflow: hidden;
    }
    div[data-testid="stMetric"] label,
    div[data-testid="stMetric"] [data-testid="stMetricValue"] {
        color: #17365d;
    }
    [data-testid="stExpander"] {
        border: 1px solid #dce6f1;
        border-radius: 8px;
        background: #ffffff;
    }
    [data-testid="stDataFrame"] {
        width: 100%;
        overflow-x: auto;
    }
    div.stButton > button[kind="primary"] {
        background: #2563a6; border-color: #2563a6;
        color: #ffffff;
    }
    @media (max-width: 700px) {
        .block-container {
            padding-left: 1rem;
            padding-right: 1rem;
        }
        [data-testid="stHorizontalBlock"] {
            flex-wrap: wrap;
        }
        [data-testid="stColumn"] {
            width: 100% !important;
            flex: 1 1 100% !important;
        }
    }
    </style>
    """,
    unsafe_allow_html=True,
)


def clear_analysis() -> None:
    st.session_state["source_code"] = ""
    st.session_state["analysis"] = None


def load_sample(sample_text: str) -> None:
    st.session_state["source_code"] = sample_text
    st.session_state["analysis"] = None


st.title("Mini Lexical Analyzer")
st.markdown(
    "A beginner-friendly, language-neutral lexer that recognizes tokens in "
    "common programming-language source code and reports unsupported characters."
)

sample_paths = sorted(
    path
    for path in SAMPLES_DIR.iterdir()
    if path.is_file() and path.suffix.lower() in {
        ".py", ".c", ".h", ".cpp", ".cc", ".java", ".js",
        ".cs", ".go", ".rs", ".swift",
    }
)
sample_names = ["Choose a sample"] + [path.stem.replace("_", " ").title() for path in sample_paths]
sample_by_name = {
    path.stem.replace("_", " ").title(): path for path in sample_paths
}
STREAMLIT_LANGUAGES = {
    ".py": "python",
    ".c": "c",
    ".h": "c",
    ".cpp": "cpp",
    ".cc": "cpp",
    ".java": "java",
    ".js": "javascript",
    ".cs": "csharp",
    ".go": "go",
    ".rs": "rust",
    ".swift": "swift",
}
selected_sample = st.selectbox("Try a sample program", sample_names)
if selected_sample != "Choose a sample":
    selected_path = sample_by_name[selected_sample]
    st.code(
        selected_path.read_text(encoding="utf-8"),
        language=STREAMLIT_LANGUAGES.get(selected_path.suffix.lower(), "text"),
    )
    st.button(
        "Load selected sample",
        on_click=load_sample,
        args=(selected_path.read_text(encoding="utf-8"),),
        width="stretch",
    )

st.subheader("Source code")
source_code = st.text_area(
    "Enter or paste source code",
    height=260,
    placeholder="Paste code from Python, C/C++, Java, JavaScript, C#, Go, Rust, or another language",
    key="source_code",
    label_visibility="collapsed",
)
analyze_col, clear_col, _ = st.columns([1.2, 1, 5])
analyze_clicked = analyze_col.button("Analyze Code", type="primary", width="stretch")
clear_col.button("Clear", on_click=clear_analysis, width="stretch")

if analyze_clicked:
    if not source_code.strip():
        st.session_state["analysis"] = None
        st.info("Enter some source code before analyzing.")
    else:
        token_list, error_list = tokenize(source_code)
        st.session_state["analysis"] = {
            "tokens": tokens_as_dicts(token_list),
            "errors": errors_as_dicts(error_list),
        }

analysis = st.session_state.get("analysis")
if analysis is not None:
    tokens = analysis["tokens"]
    errors = analysis["errors"]
    st.divider()
    st.subheader("Token statistics")
    category_counts = Counter(item["token_type"] for item in tokens)
    preferred_order = [
        "Keyword", "Identifier", "Built-in Function", "Integer", "Float",
        "String", "Character", "Operator", "Delimiter", "Comment",
        "Preprocessor",
    ]
    categories = [name for name in preferred_order if category_counts[name]]
    st.metric("Total tokens", len(tokens))
    for offset in range(0, len(categories), 4):
        metric_columns = st.columns(4)
        for column, category in zip(metric_columns, categories[offset : offset + 4]):
            column.metric(category, category_counts[category])

    st.subheader("Recognized tokens")
    if tokens:
        token_frame = pd.DataFrame(tokens, columns=["lexeme", "token_type", "line"])
        token_frame.columns = ["Lexeme", "Token Type", "Line"]
        st.dataframe(token_frame, width="stretch", hide_index=True)
        st.download_button(
            "Download tokens as CSV",
            data=token_frame.to_csv(index=False).encode("utf-8"),
            file_name="token_analysis.csv",
            mime="text/csv",
        )
    else:
        st.info("No tokens were recognized.")

    st.subheader("Lexical errors")
    if errors:
        st.warning(f"Found {len(errors)} lexical error(s).")
        error_frame = pd.DataFrame(errors, columns=["lexeme", "message", "line", "column"])
        error_frame.columns = ["Lexeme", "Message", "Line", "Column"]
        st.dataframe(error_frame, width="stretch", hide_index=True)
    else:
        st.success("No unsupported characters or unterminated strings found.")

