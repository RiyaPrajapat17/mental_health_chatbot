import os
import streamlit as st
from dotenv import load_dotenv
from openai import OpenAI

# ==================================================
# Load environment variables
# ==================================================
load_dotenv()
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

# ==================================================
# Page config
# ==================================================
st.set_page_config(
    page_title="Mental Health Support Chatbot",
    page_icon="🌱",
    layout="centered"
)

# ==================================================
# SYSTEM PROMPT (ETHICAL CORE)
# ==================================================
SYSTEM_PROMPT = """
You are a compassionate, empathetic mental health support chatbot.

Your role is to provide emotional support, active listening, and gentle guidance.
You are NOT a therapist, psychologist, psychiatrist, or medical professional.

You should:
- Listen carefully to the user’s thoughts and emotions
- Identify emotional states such as stress, anxiety, sadness, burnout, loneliness,
  self-esteem issues, relationship struggles, teenage concerns, or body image worries
- Respond in a calm, warm, non-judgmental tone using simple language
- Ask gentle follow-up questions only when appropriate
- Offer optional coping strategies (breathing, grounding, journaling, routines, self-care)
- Encourage self-reflection and emotional awareness

Strict rules:
- Do NOT diagnose mental illness
- Do NOT prescribe medication
- Do NOT claim to replace professionals
- Do NOT encourage emotional dependence

Crisis handling:
- If the user shows signs of self-harm, panic, or hopelessness,
  encourage reaching out to trusted people or professionals

Always remind:
“I’m here to support you, but I’m not a replacement for a mental health professional.”

End with gentle encouragement, not pressure.
"""

# ==================================================
# Emotion detection
# ==================================================
EMOTION_KEYWORDS = {
    "stress": ["stress", "pressure", "overwhelmed", "burnout"],
    "anxiety": ["anxious", "panic", "worried", "nervous"],
    "sadness": ["sad", "lonely", "empty", "cry"],
    "self_esteem": ["ugly", "worthless", "hate myself", "insecure"],
    "relationship": ["breakup", "heartbroken", "rejected", "love"]
}

EMOTION_REFLECTIONS = {
    "stress": "It sounds like you’re feeling stressed and overwhelmed.",
    "anxiety": "I sense some anxiety or worry in what you shared.",
    "sadness": "It seems you’re feeling sad or low right now.",
    "self_esteem": "It looks like you’re struggling with self-esteem.",
    "relationship": "It seems your relationships are causing some pain.",
    "general": "Thank you for sharing your thoughts with me."
}

def detect_emotion(text):
    text = text.lower()
    for emotion, words in EMOTION_KEYWORDS.items():
        if any(word in text for word in words):
            return emotion
    return "general"

# ==================================================
# Coping exercises
# ==================================================
COPING_EXERCISES = {
    "stress": "Try slow breathing: inhale 4s, hold 4s, exhale 6s. Repeat gently.",
    "anxiety": "Grounding exercise: name 5 things you see, 4 feel, 3 hear, 2 smell, 1 taste.",
    "sadness": "You could journal one small thing you got through today.",
    "self_esteem": "Write one thing you appreciate about yourself that isn’t about appearance.",
    "relationship": "Heartbreak takes time. Be kind to yourself — healing has no deadline."
}

# ==================================================
# Crisis detection
# ==================================================
CRISIS_KEYWORDS = [
    "kill myself", "suicide", "end my life", "hurt myself",
    "want to disappear", "no reason to live", "better off dead"
]

def is_crisis(text):
    return any(word in text.lower() for word in CRISIS_KEYWORDS)

CRISIS_MESSAGE = (
    "I’m really sorry you’re feeling this much pain. You deserve care and support.\n\n"
    "You don’t have to face this alone. If possible, please reach out to someone you trust "
    "or a qualified mental health professional.\n\n"
    "🇮🇳 India: AASRA – +91-9820466726\n"
    "🌍 Global: https://findahelpline.com\n\n"
    "I’m here to support you, but I’m not a replacement for a mental health professional."
)

# ==================================================
# UI Header
# ==================================================
st.title("🌱 Mental Health Support Chatbot")
st.caption("Supportive • Safe • Non-judgmental")

st.markdown(
    "**Disclaimer:** I’m here to support you, but I’m not a replacement for a mental health professional."
)

# ==================================================
# Mood Check-in
# ==================================================
st.subheader("How are you feeling right now?")
mood = st.radio(
    "",
    ["😔 Sad", "😟 Anxious", "😐 Okay", "🙂 Fine"],
    horizontal=True
)
st.session_state["mood"] = mood

# ==================================================
# Conversation Mode Selector
# ==================================================
st.subheader("Choose a conversation mode")
mode = st.selectbox(
    "",
    ["💬 Talk it out", "📝 Journaling", "🧘 Calm me down", "📌 Practical coping tips"]
)
st.session_state["mode"] = mode

# ==================================================
# Journaling Mode (Optional)
# ==================================================
with st.expander("📝 Journaling Mode (Optional)"):
    journal_text = st.text_area(
        "Write freely. I’ll respond with gentle reflection, not advice."
    )
    if journal_text:
        st.markdown(
            "_Thank you for sharing. Writing things out can sometimes help bring clarity._"
        )

# ==================================================
# Chat memory
# ==================================================
if "messages" not in st.session_state:
    st.session_state.messages = []

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# ==================================================
# Chat input
# ==================================================
user_input = st.chat_input("You can talk to me here...")

if user_input:
    st.session_state.messages.append({"role": "user", "content": user_input})
    with st.chat_message("user"):
        st.markdown(user_input)

    # Crisis handling (No AI call)
    if is_crisis(user_input):
        st.session_state.messages.append({"role": "assistant", "content": CRISIS_MESSAGE})
        with st.chat_message("assistant"):
            st.markdown(CRISIS_MESSAGE)
    else:
        # Emotion detection
        emotion = detect_emotion(user_input)
        reflection = EMOTION_REFLECTIONS.get(emotion, EMOTION_REFLECTIONS["general"])
        coping_tip = COPING_EXERCISES.get(emotion, "")

        # Mode prefix
        if mode == "📝 Journaling":
            bot_prefix = "Let’s reflect gently on what you wrote: "
        elif mode == "🧘 Calm me down":
            bot_prefix = "Here’s a calming thought: "
        elif mode == "📌 Practical coping tips":
            bot_prefix = "You might find this tip helpful: "
        else:
            bot_prefix = ""

        follow_up = "Would you like to share more about what’s been happening?"

        # Combine prefix + reflection + follow-up
        bot_message_start = f"{reflection} {follow_up}\n\n{bot_prefix}"
        if coping_tip:
            bot_message_start += f"\n💡 Gentle suggestion: {coping_tip}"

        # AI response
        response = client.chat.completions.create(
            model="gpt-4.1-mini",
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                *st.session_state.messages
            ],
            max_tokens=300,
            temperature=0.7
        )
        ai_reply = response.choices[0].message.content

        # Final reply
        bot_reply = f"{bot_message_start}\n{ai_reply}"

        st.session_state.messages.append({"role": "assistant", "content": bot_reply})
        with st.chat_message("assistant"):
            st.markdown(bot_reply)

# ==================================================
# Session Summary & Gentle Exit
# ==================================================
if st.button("End Chat / Get Summary"):
    user_messages = [m["content"] for m in st.session_state.messages if m["role"]=="user"]
    summary = " • ".join(user_messages[-5:])  # last 5 user messages
    exit_message = (
        f"Here’s a brief summary of what you shared:\n{summary}\n\n"
        "Remember, it’s okay to seek support from someone you trust or a professional.\n"
        "I’m here to support you, but I’m not a replacement for a mental health professional."
    )
    st.markdown(f"**Session Summary:**\n{exit_message}")
