import streamlit as st
import requests

# ================== API CONFIG ==================
API_URL = "http://127.0.0.1:8000"

st.set_page_config(
    page_title="Student Performance Chatbot",
    page_icon="🎓",
    layout="wide"
)

# ================== SESSION STATE ==================
if "conversation_history" not in st.session_state:
    st.session_state.conversation_history = []

if "current_student_id" not in st.session_state:
    st.session_state.current_student_id = ""

if "messages" not in st.session_state:
    st.session_state.messages = []

# 🔑 IMPORTANT: suggestion key counter
if "suggestion_counter" not in st.session_state:
    st.session_state.suggestion_counter = 0

# ================== UI ==================
st.title("🎓 Student Performance Chatbot")
st.markdown("**Zeeshan's Bot** - Ask questions, get suggestions, and have natural conversations!")

# ================== SIDEBAR ==================
with st.sidebar:
    st.header("📊 Student Selection")

    try:
        response = requests.get(f"{API_URL}/students")
        if response.status_code == 200:
            students = response.json()["students"]

            student_options = {
                f"{s['student_id']} - {s['name']}": s["student_id"]
                for s in students
            }

            selected = st.selectbox(
                "Choose a student:",
                options=list(student_options.keys()),
                index=0
            )

            selected_student_id = student_options[selected]

            if selected_student_id != st.session_state.current_student_id:
                st.session_state.current_student_id = selected_student_id
                st.session_state.conversation_history = []
                st.session_state.messages = []
                st.session_state.suggestion_counter = 0
                st.rerun()

    except:
        st.error("⚠️ Cannot connect to API. Please start the backend server.")
        st.code("cd api && uvicorn main:app --reload")

    st.markdown("---")

    if st.button("🔄 New Conversation", use_container_width=True):
        st.session_state.conversation_history = []
        st.session_state.messages = []
        st.session_state.suggestion_counter = 0
        st.rerun()

    st.markdown("---")
    st.markdown("### 💡 Quick Start")
    st.info("""
    **Try asking:**
    - How is this student doing?
    - What subjects need work?
    - Show attendance details
    - Compare all subjects
    """)

# ================== CHAT HISTORY ==================
st.markdown("---")

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

        # Performance badge
        if message["role"] == "assistant" and message.get("performance_category"):
            cat = message["performance_category"]
            if cat == "Fantastic":
                st.success(f"🌟 **{cat}** Performance")
            elif cat == "Average":
                st.info(f"📈 **{cat}** Performance")
            elif cat == "Below Average":
                st.warning(f"📉 **{cat}** Performance")

        # Suggested questions
        if message["role"] == "assistant" and message.get("suggestions"):
            st.markdown("**💭 Suggested questions:**")
            cols = st.columns(2)

            for idx, suggestion in enumerate(message["suggestions"][:4]):
                key = f"sug_{st.session_state.suggestion_counter}_{idx}"
                with cols[idx % 2]:
                    if st.button(suggestion, key=key, use_container_width=True):
                        st.session_state.suggestion_counter += 1
                        st.session_state.pending_message = suggestion
                        st.rerun()

# ================== INPUT ==================
if "pending_message" in st.session_state:
    user_message = st.session_state.pending_message
    del st.session_state.pending_message
else:
    user_message = st.chat_input("Ask about the student's performance...")

# ================== PROCESS MESSAGE ==================
if user_message:
    st.session_state.messages.append({
        "role": "user",
        "content": user_message
    })

    with st.chat_message("user"):
        st.markdown(user_message)

    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            try:
                response = requests.post(
                    f"{API_URL}/chat",
                    json={
                        "student_id": st.session_state.current_student_id,
                        "message": user_message,
                        "conversation_history": st.session_state.conversation_history
                    },
                    timeout=60
                )

                if response.status_code == 200:
                    data = response.json()
                    bot_response = data["response"]

                    st.markdown(bot_response)

                    if data.get("performance_category"):
                        cat = data["performance_category"]
                        if cat == "Fantastic":
                            st.success(f"🌟 **{cat}** Performance")
                        elif cat == "Average":
                            st.info(f"📈 **{cat}** Performance")
                        elif cat == "Below Average":
                            st.warning(f"📉 **{cat}** Performance")

                    if data.get("suggestions"):
                        st.markdown("**💭 Suggested questions:**")
                        cols = st.columns(2)

                        for idx, suggestion in enumerate(data["suggestions"][:4]):
                            key = f"sug_new_{st.session_state.suggestion_counter}_{idx}"
                            with cols[idx % 2]:
                                if st.button(suggestion, key=key, use_container_width=True):
                                    st.session_state.suggestion_counter += 1
                                    st.session_state.pending_message = suggestion
                                    st.rerun()

                    st.session_state.conversation_history = data["conversation_history"]

                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": bot_response,
                        "performance_category": data.get("performance_category"),
                        "suggestions": data.get("suggestions", [])
                    })

                    st.rerun()

                else:
                    st.error("❌ API Error")

            except Exception as e:
                st.error(f"Error: {str(e)}")

# ================== FOOTER ==================
st.markdown("---")
st.caption("💬 Conversational AI powered by FastAPI, LangChain & HuggingFace 🚀")
