
import os
import glob
import uuid

import streamlit as st
from langchain.messages import HumanMessage, ToolMessage
from weather_agent import weather_agent


# =====================================
# PAGE CONFIG
# =====================================

st.set_page_config(
    page_title="StormWatch | Weather Intelligence",
    page_icon="⛈️",
    layout="wide"
)


# =====================================
# CSS
# =====================================

st.markdown("""
<style>

.stApp {
    background: #f4f7fb;
}

[data-testid="stHeader"] {
    background: transparent;
}

[data-testid="stSidebar"] {
    background: #e8eef7;
}

.block-container {
    padding-top: 1.5rem;
    padding-bottom: 1rem;
    max-width: 1500px;
}

.main-title {
    font-size: 32px;
    font-weight: 750;
    color: #12345a;
    margin-bottom: 3px;
}

.subtitle {
    color: #64748b;
    font-size: 14px;
    margin-bottom: 12px;
}

[data-testid="stMetric"] {
    background: white;
    padding: 12px;
    border-radius: 12px;
    border: 1px solid #dce5f0;
}

[data-testid="stMetricLabel"] {
    color: #64748b;
}

[data-testid="stMetricValue"] {
    color: #12345a;
}

.stButton button,
.stFormSubmitButton button {
    background-color: #1769aa;
    color: white;
    border-radius: 8px;
    border: none;
    height: 42px;
}

.stTextInput input {
    border-radius: 8px;
    height: 42px;
}

.footer {
    text-align: center;
    color: #64748b;
    font-size: 12px;
    padding: 8px;
}

hr {
    margin-top: 12px;
    margin-bottom: 12px;
}

</style>
""", unsafe_allow_html=True)


# =====================================
# SESSION STATE
# =====================================

if "messages" not in st.session_state:
    st.session_state.messages = []

if "thread_id" not in st.session_state:
    st.session_state.thread_id = str(uuid.uuid4())

if "weather" not in st.session_state:
    st.session_state.weather = {}

if "confirm_delete_all" not in st.session_state:
    st.session_state.confirm_delete_all = False


# =====================================
# HELPER FUNCTIONS
# =====================================

def get_text(message):

    content = getattr(message, "content", "")

    if isinstance(content, str):
        return content

    if isinstance(content, list):
        return "\n".join(
            item.get("text", "") if isinstance(item, dict)
            else str(item)
            for item in content
        )

    return str(content)


def find_pdf(messages):

    human_indexes = [
        i for i, msg in enumerate(messages)
        if isinstance(msg, HumanMessage)
    ]

    if not human_indexes:
        return None

    last_human = human_indexes[-1]

    for msg in reversed(messages[last_human:]):

        if (
            isinstance(msg, ToolMessage)
            and getattr(msg, "name", "") == "save_analysis_pdf"
        ):

            path = get_text(msg).strip()

            if path.endswith(".pdf") and os.path.exists(path):
                return path

    return None


def extract_weather(messages):

    weather = {}

    for msg in messages:

        if (
            isinstance(msg, ToolMessage)
            and getattr(msg, "name", "") == "get_live_weather"
        ):

            content = get_text(msg)

            for line in content.splitlines():

                if ":" in line:
                    key, value = line.split(":", 1)
                    weather[key.strip().lower()] = value.strip()

    return weather


def add_unit(value, unit):

    if value is None or str(value).strip() in ("", "—", "None"):
        return "—"

    value = str(value).strip()

    if unit.lower() in value.lower():
        return value

    return f"{value} {unit}"


def download_pdf(path, key):

    if path and os.path.exists(path):

        with open(path, "rb") as file:

            st.download_button(
                "📄 Download PDF",
                file.read(),
                file_name=os.path.basename(path),
                mime="application/pdf",
                key=key,
                use_container_width=True
            )


# =====================================
# SIDEBAR
# =====================================

with st.sidebar:

    st.title("⛈️ StormWatch")
    st.caption("Weather Intelligence System")

    st.divider()

    if st.button("➕ New Chat", use_container_width=True):

        st.session_state.messages = []
        st.session_state.thread_id = str(uuid.uuid4())
        st.session_state.weather = {}

        st.rerun()

    st.subheader("📚 Saved Reports")

    report_folder = "ai_weather_analyst/reports"

    os.makedirs(report_folder, exist_ok=True)

    reports = sorted(
        glob.glob(os.path.join(report_folder, "*.pdf")),
        key=os.path.getmtime,
        reverse=True
    )

    if not reports:

        st.info("No reports available yet.")

    else:

        st.caption(f"Total Reports: {len(reports)}")

        if st.button("🗑️ Delete All Reports",
                     use_container_width=True):

            st.session_state.confirm_delete_all = True

        if st.session_state.confirm_delete_all:

            st.warning("Delete all saved reports?")

            col1, col2 = st.columns(2)

            with col1:

                if st.button("Yes", key="yes_delete"):

                    for report in reports:
                        if os.path.exists(report):
                            os.remove(report)

                    st.session_state.confirm_delete_all = False
                    st.rerun()

            with col2:

                if st.button("Cancel", key="cancel_delete"):

                    st.session_state.confirm_delete_all = False
                    st.rerun()

        st.divider()

        for i, report in enumerate(reports[:10]):

            st.caption(f"📄 {os.path.basename(report)}")

            col1, col2 = st.columns([3, 1])

            with col1:

                with open(report, "rb") as file:

                    st.download_button(
                        "⬇️ Download",
                        file.read(),
                        file_name=os.path.basename(report),
                        mime="application/pdf",
                        key=f"report_{i}",
                        use_container_width=True
                    )

            with col2:

                if st.button("🗑️", key=f"delete_{i}"):

                    os.remove(report)
                    st.rerun()


    st.divider()

    st.caption(
        "AI-powered weather insights. "
        "Always follow official weather warnings."
    )


# =====================================
# MAIN HEADER
# =====================================

st.markdown(
    '<div class="main-title">'
    '⛈️ Weather & Storm Prediction Agent'
    '</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">'
    'Live weather updates, rainfall forecasts '
    'and storm analysis for cities worldwide.'
    '</div>',
    unsafe_allow_html=True
)


# =====================================
# WEATHER CARDS
# =====================================

st.subheader("🌍 Current Weather Information")

weather = st.session_state.weather

c1, c2, c3, c4 = st.columns(4)

with c1:
    st.metric(
        "🌡️ Temperature",
        add_unit(weather.get("temperature_2m", "—"), "°C")
    )

with c2:
    st.metric(
        "💧 Humidity",
        add_unit(weather.get("relative_humidity_2m", "—"), "%")
    )

with c3:
    st.metric(
        "💨 Wind Speed",
        add_unit(weather.get("wind_speed_10m", "—"), "km/h")
    )

with c4:
    st.metric(
        "🌧️ Rain",
        add_unit(weather.get("rain", "—"), "mm")
    )


# =====================================
# CHAT HISTORY
# =====================================

st.divider()

st.subheader("🤖 Chat with Weather Agent")

for i, msg in enumerate(st.session_state.messages):

    with st.chat_message(msg["role"]):

        st.markdown(msg["content"])

        if msg.get("pdf"):
            download_pdf(msg["pdf"], f"chat_pdf_{i}")


# =====================================
# SIMPLE SEARCH BAR
# =====================================

with st.form("weather_search", clear_on_submit=True):

    col1, col2 = st.columns([5, 1])

    with col1:

        question = st.text_input(
            "Search",
            placeholder="Search...",
            label_visibility="collapsed"
        )

    with col2:

        submitted = st.form_submit_button(
            "🔍 Search",
            use_container_width=True
        )


# =====================================
# AGENT RESPONSE
# =====================================

if submitted and question.strip():

    question = question.strip()

    st.session_state.messages.append({
        "role": "user",
        "content": question
    })

    with st.spinner("⛈️ Checking live weather and analyzing..."):

        try:

            response = weather_agent.invoke(
                {
                    "messages": [
                        HumanMessage(content=question)
                    ]
                },
                config={
                    "configurable": {
                        "thread_id": st.session_state.thread_id
                    }
                }
            )

            messages = response["messages"]

            answer = get_text(messages[-1])

            pdf_path = find_pdf(messages)

            new_weather = extract_weather(messages)

            if new_weather:
                st.session_state.weather.update(new_weather)

        except Exception as e:

            answer = (
                f"⚠️ Agent error: {type(e).__name__}. "
                "Please try again."
            )

            pdf_path = None

    st.session_state.messages.append({
        "role": "assistant",
        "content": answer,
        "pdf": pdf_path
    })

    st.rerun()


# =====================================
# FOOTER
# =====================================

st.divider()

st.markdown("""
<div class="footer">
    ⛈️ <b>StormWatch | Weather Intelligence</b><br>
    AI-Powered Weather Analysis and Storm Prediction
    <br>
    Always verify severe weather warnings with official authorities.
</div>
""", unsafe_allow_html=True)
