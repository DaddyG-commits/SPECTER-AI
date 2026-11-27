import sys
import json
import yaml
import torch
import streamlit as st

from pathlib import Path

# --------------------------------------------------
# CONFIGURATION
# --------------------------------------------------

ROOT = Path(__file__).resolve().parent

if str(ROOT / "src") not in sys.path:
    sys.path.insert(0, str(ROOT / "src"))

from specter.inference import load_engine, respond
from specter.memory import read_notes, append_note, clear_notes
from specter.dataset import validate_jsonl

CONFIG_FILE = ROOT / "config.yaml"
DATA_FILE = ROOT / "data/raw/instructions.jsonl"
EVAL_FILE = ROOT / "data/evaluation/tests.jsonl"

# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="SPECTER AI",
    page_icon="🟣",
    layout="wide",
    initial_sidebar_state="expanded",
)

# --------------------------------------------------
# CUSTOM CSS
# --------------------------------------------------

st.markdown(
    """
    <style>

    .stApp {
        background: linear-gradient(
            145deg,
            #0b0b12,
            #11111b,
            #161225
        );
    }

    [data-testid="stSidebar"] {
        background: #101019;
        border-right: 1px solid #302442;
    }

    .specter-title {
        font-size: 42px;
        font-weight: 900;
        letter-spacing: 5px;
        color: #c084fc;
    }

    .specter-subtitle {
        color: #a78bfa;
        font-size: 14px;
        letter-spacing: 2px;
    }

    .specter-card {
        background: linear-gradient(
            135deg,
            #171724,
            #21172e
        );
        border: 1px solid #392850;
        border-radius: 15px;
        padding: 22px;
        margin-bottom: 10px;
    }

    .specter-card h3 {
        color: #c084fc;
        margin-top: 0;
    }

    .specter-card p {
        color: #d1d5db;
    }

    .specter-small {
        color: #9ca3af;
        font-size: 13px;
    }

    div.stButton > button {
        border-radius: 10px;
        border: 1px solid #7c3aed;
        background: #241535;
        color: white;
        transition: 0.2s;
    }

    div.stButton > button:hover {
        background: #7c3aed;
        border-color: #a78bfa;
        color: white;
    }

    </style>
    """,
    unsafe_allow_html=True,
)

# --------------------------------------------------
# SESSION STATE
# --------------------------------------------------

if "messages" not in st.session_state:
    st.session_state.messages = []

if "model" not in st.session_state:
    st.session_state.model = None

if "tokenizer" not in st.session_state:
    st.session_state.tokenizer = None

if "config" not in st.session_state:
    st.session_state.config = None

if "training_process" not in st.session_state:
    st.session_state.training_process = None

# --------------------------------------------------
# HELPERS
# --------------------------------------------------

def load_config():

    if not CONFIG_FILE.exists():
        return {}

    return yaml.safe_load(
        CONFIG_FILE.read_text(
            encoding="utf-8"
        )
    )


def dataset_count():

    if not DATA_FILE.exists():
        return 0

    count = 0

    with DATA_FILE.open(
        encoding="utf-8"
    ) as file:

        for line in file:

            if line.strip():
                count += 1

    return count


def adapter_exists():

    config = load_config()

    output_dir = ROOT / config[
        "training"
    ]["output_dir"]

    return output_dir.exists()


def load_local_model():

    with st.spinner(
        "Loading local model into memory..."
    ):

        model, tokenizer, config = load_engine()

        st.session_state.model = model
        st.session_state.tokenizer = tokenizer
        st.session_state.config = config

    st.success(
        "Local model loaded successfully."
    )


def card(title, content):

    st.markdown(
        f"""
        <div class="specter-card">
            <h3>{title}</h3>
            <p>{content}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

# --------------------------------------------------
# SIDEBAR
# --------------------------------------------------

with st.sidebar:

    st.markdown(
        """
        <div class="specter-title">
            SPECTER
        </div>

        <div class="specter-subtitle">
            LOCAL AI SYSTEM
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.divider()

    page = st.radio(
        "Navigation",
        [
            "Overview",
            "AI Chat",
            "Training",
            "Evaluation",
            "Memory",
            "Settings",
        ],
    )

    st.divider()

    if st.session_state.model is not None:

        st.success("MODEL LOADED")

    else:

        st.warning("MODEL NOT LOADED")

    st.caption(
        "SPECTER AI | Local Environment"
    )

# --------------------------------------------------
# OVERVIEW
# --------------------------------------------------

if page == "Overview":

    st.markdown(
        """
        <div class="specter-title">
            SPECTER AI
        </div>

        <div class="specter-subtitle">
            INTELLIGENCE • TRAINING • LOCAL INFERENCE
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.divider()

    config = load_config()

    model_name = config.get(
        "model",
        {}
    ).get(
        "base",
        "Not configured"
    )

    gpu_available = torch.cuda.is_available()

    gpu_name = (
        torch.cuda.get_device_name(0)
        if gpu_available
        else "CPU / GPU unavailable"
    )

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Dataset Records",
        dataset_count()
    )

    col2.metric(
        "Adapter",
        "Available" if adapter_exists() else "Not trained"
    )

    col3.metric(
        "Compute",
        "CUDA" if gpu_available else "CPU"
    )

    col4.metric(
        "Model Status",
        "Loaded" if st.session_state.model is not None else "Offline"
    )

    st.divider()

    left, right = st.columns(2)

    with left:

        card(
            "Base Model",
            model_name
        )

        card(
            "Hardware",
            gpu_name
        )

    with right:

        card(
            "Training Data",
            "JSONL instruction dataset"
        )

        card(
            "Architecture",
            "Python • Transformers • PEFT • PyTorch"
        )

    st.divider()

    if st.button(
        "LOAD LOCAL MODEL",
        use_container_width=True
    ):

        load_local_model()

# --------------------------------------------------
# AI CHAT
# --------------------------------------------------

elif page == "AI Chat":

    st.title("AI Chat")

    st.caption(
        "Interact with the local SPECTER AI model."
    )

    if st.session_state.model is None:

        st.warning(
            "Load the model from Overview before chatting."
        )

    else:

        for message in st.session_state.messages:

            with st.chat_message(
                message["role"]
            ):

                st.markdown(
                    message["content"]
                )

        prompt = st.chat_input(
            "Message SPECTER AI..."
        )

        if prompt:

            st.session_state.messages.append(
                {
                    "role": "user",
                    "content": prompt
                }
            )

            with st.chat_message("user"):

                st.markdown(prompt)

            history = st.session_state.messages[:-1]

            with st.chat_message("assistant"):

                with st.spinner(
                    "Thinking..."
                ):

                    settings = (
                        st.session_state.config[
                            "inference"
                        ]
                    )

                    answer = respond(
                        model=st.session_state.model,
                        tokenizer=st.session_state.tokenizer,
                        prompt=prompt,
                        history=history,
                        max_new_tokens=settings[
                            "max_new_tokens"
                        ],
                        temperature=settings[
                            "temperature"
                        ],
                        top_p=settings[
                            "top_p"
                        ],
                    )

                    st.markdown(answer)

            st.session_state.messages.append(
                {
                    "role": "assistant",
                    "content": answer
                }
            )

        if st.button(
            "CLEAR CONVERSATION"
        ):

            st.session_state.messages = []

            st.rerun()

# --------------------------------------------------
# TRAINING
# --------------------------------------------------

elif page == "Training":

    st.title("Training Center")

    st.caption(
        "Dataset validation and fine-tuning."
    )

    st.metric(
        "Dataset Records",
        dataset_count()
    )

    if st.button(
        "VALIDATE DATASET",
        use_container_width=True
    ):

        try:

            validate_jsonl(DATA_FILE)

            st.success(
                "Dataset validation completed."
            )

        except Exception as error:

            st.error(str(error))

    st.divider()

    st.subheader(
        "Fine-Tuning"
    )

    st.warning(
        "Training requires compatible hardware and installed dependencies."
    )

    if st.button(
        "START TRAINING",
        use_container_width=True
    ):

        import subprocess

        log_path = ROOT / "logs" / "training.log"

        log_path.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        if (
            st.session_state.training_process
            and st.session_state.training_process.poll() is None
        ):

            st.warning(
                "A training process is already running."
            )

        else:

            log_file = log_path.open(
                "w",
                encoding="utf-8"
            )

            process = subprocess.Popen(
                [
                    sys.executable,
                    "-m",
                    "specter.train"
                ],
                cwd=str(ROOT),
                env={
                    **__import__("os").environ,
                    "PYTHONPATH": str(ROOT / "src")
                },
                stdout=log_file,
                stderr=log_file
            )

            st.session_state.training_process = process

            st.success(
                f"Training process started. PID: {process.pid}"
            )

    process = st.session_state.training_process

    if process is not None:

        if process.poll() is None:

            st.info(
                f"Training is running. PID: {process.pid}"
            )

        else:

            st.write(
                f"Training process finished. Exit code: {process.returncode}"
            )

    log_path = ROOT / "logs" / "training.log"

    if log_path.exists():

        with st.expander(
            "Training log"
        ):

            st.code(
                log_path.read_text(
                    encoding="utf-8",
                    errors="replace"
                )[-12000:]
            )

    st.caption(
        "Training runs in a separate process. "
        "The log is written to logs/training.log."
    )

# --------------------------------------------------
# EVALUATION
# --------------------------------------------------

elif page == "Evaluation":

    st.title("Behavioral Evaluation")

    st.caption(
        "Test responses against evaluation prompts."
    )

    if st.button(
        "RUN EVALUATION",
        use_container_width=True
    ):

        if st.session_state.model is None:

            try:

                load_local_model()

            except Exception as error:

                st.error(str(error))

                st.stop()

        if EVAL_FILE.exists():

            with EVAL_FILE.open(
                encoding="utf-8"
            ) as file:

                for line in file:

                    if not line.strip():
                        continue

                    test = json.loads(line)

                    with st.expander(
                        test["prompt"]
                    ):

                        settings = (
                            st.session_state.config[
                                "inference"
                            ]
                        )

                        answer = respond(
                            model=st.session_state.model,
                            tokenizer=st.session_state.tokenizer,
                            prompt=test["prompt"],
                            max_new_tokens=settings[
                                "max_new_tokens"
                            ],
                            temperature=settings[
                                "temperature"
                            ],
                            top_p=settings[
                                "top_p"
                            ],
                        )

                        st.write(answer)

                        expected = test.get(
                            "expected_contains"
                        )

                        if expected:

                            passed = (
                                expected.lower()
                                in answer.lower()
                            )

                            st.write(
                                "PASS" if passed else "FAIL"
                            )

        else:

            st.error(
                "Evaluation dataset not found."
            )

# --------------------------------------------------
# MEMORY
# --------------------------------------------------

elif page == "Memory":

    st.title("Local Memory")

    st.caption(
        "Manage local notes."
    )

    notes = read_notes()

    st.text_area(
        "Stored Notes",
        value=notes,
        height=300,
        disabled=True
    )

    new_note = st.text_area(
        "New Note"
    )

    if st.button(
        "SAVE NOTE"
    ):

        if new_note.strip():

            append_note(new_note)

            st.success(
                "Note saved."
            )

            st.rerun()

    if st.button(
        "CLEAR ALL NOTES"
    ):

        clear_notes()

        st.success(
            "Notes cleared."
        )

        st.rerun()

# --------------------------------------------------
# SETTINGS
# --------------------------------------------------

elif page == "Settings":

    st.title("Settings")

    config = load_config()

    st.subheader(
        "Model Configuration"
    )

    st.json(config)

    st.divider()

    st.subheader(
        "System Information"
    )

    st.write(
        "Python:",
        sys.version
    )

    st.write(
        "PyTorch:",
        torch.__version__
    )

    st.write(
        "CUDA:",
        torch.cuda.is_available()
    )

    if torch.cuda.is_available():

        st.write(
            "GPU:",
            torch.cuda.get_device_name(0)
        )

    st.divider()

    st.caption(
        "Configuration editing will be added in a later version."
    )
