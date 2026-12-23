"""Chat UI for the FAQ bot - CodeAlpha AI Internship, Task 2."""
import streamlit as st

from chatbot import FAQBot

st.set_page_config(page_title="FAQ Chatbot")
st.title("Online Store FAQ Chatbot")
st.caption("Ask about orders, delivery, returns, payments and more.")

bot = st.cache_resource(FAQBot)()
history = st.session_state.setdefault("history", [])

if question := st.chat_input("Type your question"):
    answer, score = bot.reply(question)
    history.append(("user", question))
    history.append(("assistant", f"{answer}\n\n*Match score: {score:.2f}*"))

for role, message in history:
    st.chat_message(role).write(message)
