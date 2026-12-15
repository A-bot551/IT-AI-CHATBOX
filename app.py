
import json
import re
from pathlib import Path

import streamlit as st
from ai_engine import generate_response
from knowledge_base import load_knowledge


st.set_page_config(
    page_title="East African Growers | IT Helpdesk",
    page_icon="🤖",
    layout="wide"
)


# Load registered applications
def load_applications():
    path = Path("applications.json")

    if not path.exists():
        return []

    try:
        with path.open("r", encoding="utf-8") as file:
            data = json.load(file)
            return data.get("applications", [])
    except (json.JSONDecodeError, OSError):
        return []


# Normalize words for matching
def normalize(text):
    return re.sub(r"[^a-z0-9]", "", text.lower())


# Find relevant company applications
def find_applications(message, applications):
    query = normalize(message)
    matches = []

    for app in applications:
        search_terms = [
            app.get("name", ""),
            *app.get("keywords", [])
        ]

        for term in search_terms:
            term = normalize(term)

            if term and term in query:
                matches.append(app)
                break

    return matches


# Load information
applications = load_applications()
context = load_knowledge()


# Default instructions
DEFAULT_INSTRUCTIONS = """
You are the East African Growers IT Helpdesk Assistant.

Your responsibilities:
1. Assist employees with everyday IT problems.
2. Help troubleshoot computers, printers and networks.
3. Assist with email and software problems.
4. Guide employees through technical issues step by step.
5. Provide company application links when requested.
6. Use simple, professional and friendly English.
7. Never invent company policies, procedures or URLs.
8. If you cannot resolve an issue, recommend contacting IT Helpdesk.
9. Ask questions when you need more information.
"""


# Initialize session state
if "messages" not in st.session_state:
    st.session_state.messages = []


# Sidebar
with st.sidebar:
    st.title("⚙️ IT Settings")

    instructions = st.text_area(
        "Chatbot Instructions",
        value=DEFAULT_INSTRUCTIONS,
        height=280
    )

    st.divider()

    st.subheader("Company Applications")

    for app in applications:
        st.markdown(f"**{app['name']}**")
        st.caption(app["description"])
        st.markdown(f"[Open application]({app['url']})")

    st.divider()

    st.caption("East African Growers | IT Support")

    if st.button("Clear Conversation"):
        st.session_state.messages = []
        st.rerun()


# Main interface
st.title("🤖 East African Growers IT Assistant")

st.write(
    "Welcome! I can help you troubleshoot IT problems "
    "and access company applications."
)

st.caption(
    "Ask me about computers, networks, printers, software "
    "or company application links."
)


# Display previous messages
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])


# Process user questions
if prompt := st.chat_input("How can I help you today?"):

    st.session_state.messages.append({
        "role": "user",
        "content": prompt
    })

    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):

        matching_apps = find_applications(
            prompt,
            applications
        )

        if matching_apps:

            answer_parts = [
                "Here are the matching company applications:\n"
            ]

            for app in matching_apps:
                url = app["url"]

                if not url.startswith("https://"):
                    continue

                answer_parts.append(
                    f"### {app['name']}\n"
                    f"{app['description']}\n\n"
                    f"[Open {app['name']}]({url})"
                )

            answer = "\n\n".join(answer_parts)

            st.markdown(answer)

        else:

            with st.spinner("Checking your IT question..."):

                answer = generate_response(
                    prompt,
                    context,
                    instructions
                )

            st.markdown(answer)

    st.session_state.messages.append({
        "role": "assistant",
        "content": answer
    })
