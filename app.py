# Operating-system helpers are used to read the API key.
import os

# dotenv loads environment variables from the local .env file.
import dotenv

# Streamlit provides the web interface and browser session state.
import streamlit as st

# Import the reusable chatbot logic defined in chat_bot.py.
from chat_bot import ChatBot

# Load OPENAI_API_KEY before checking or using it.
dotenv.load_dotenv()

# Configure browser title, icon, and overall page layout.
st.set_page_config(
    page_title="AI Chatbot",
    page_icon=":material/smart_toy:",
    layout="centered",
)

# Display the main heading and a short page description.
st.title("AI Chatbot")
st.caption("Conversation with memory and token usage")

# Read the key once at the start of each Streamlit rerun.
api_key = os.getenv("OPENAI_API_KEY", "").strip()

# Prevent the page from starting if the key is missing or still a placeholder.
if not api_key or api_key == "your_new_api_key":
    st.warning(
        "Add a valid Groq API key to `.env` using "
        "`OPENAI_API_KEY=your_key`, then refresh this page.",
        icon=":material/key:",
    )
    st.info(
        "The previous key was replaced because it may have been exposed. "
        "Generate a new key from your Groq account before retrying.",
    )

    # Stop this page before chatbot initialization and avoid a second error.
    st.stop()

# Create one chatbot object for this browser session.
# The state key prevents the model history from resetting on every Streamlit rerun.
if "chatbot" not in st.session_state:
    st.session_state.chatbot = ChatBot()

# Store the visible conversation in Streamlit session state.
if "messages" not in st.session_state:
    st.session_state.messages = []

# Store token details for display in the sidebar.
if "usage" not in st.session_state:
    st.session_state.usage = {
        "prompt": 0,
        "completion": 0,
        "conversation": 0,
    }


def clear_chat():
    """Reset both visible messages and underlying chatbot state."""

    # Recreate the chatbot so its conversation history and token total reset.
    st.session_state.chatbot = ChatBot()

    # Clear the messages displayed in the main chat area.
    st.session_state.messages = []

    # Reset sidebar token metrics to zero.
    st.session_state.usage = {
        "prompt": 0,
        "completion": 0,
        "conversation": 0,
    }


# Put conversation controls and usage details in the sidebar.
with st.sidebar:
    st.header("Conversation")

    # The callback runs before the rerun and resets all chat state.
    st.button(
        "Clear chat",
        icon=":material/delete:",
        type="tertiary",
        width="stretch",
        on_click=clear_chat,
    )

    st.subheader("Token usage")

    # Metrics show values saved in Streamlit session state.
    st.metric("Prompt", st.session_state.usage["prompt"])
    st.metric("Completion", st.session_state.usage["completion"])
    st.metric("Conversation", st.session_state.usage["conversation"])


# Redraw previously saved user and assistant messages after every rerun.
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])


# Create the chat input and disable submission while a response is being generated.
prompt = st.chat_input("Ask a question", submit_mode="disable")

# Only call the API after the user submits a non-empty prompt.
if prompt:
    # Save the user message so it remains visible if the page reruns.
    st.session_state.messages.append({"role": "user", "content": prompt})

    # Immediately display the user message in the chat layout.
    with st.chat_message("user"):
        st.markdown(prompt)

    # Generate a response and display it in an assistant chat bubble.
    with st.chat_message("assistant", avatar=":material/smart_toy:"):
        try:
            # Show progress while the API request is running.
            with st.spinner("Thinking..."):
                (
                    answer,
                    prompt_tokens,
                    completion_tokens,
                    response_tokens,
                ) = st.session_state.chatbot.bot(prompt)

            # Render the answer as Markdown in the assistant message.
            st.markdown(answer)

            # Save the response so conversation history survives reruns.
            st.session_state.messages.append(
                {"role": "assistant", "content": answer}
            )

            # Store the latest response usage and cumulative conversation usage.
            st.session_state.usage["prompt"] = prompt_tokens
            st.session_state.usage["completion"] = completion_tokens
            st.session_state.usage["conversation"] = (
                st.session_state.chatbot.cumulative_tokens
            )
        except Exception as error:
            # Keep the app running and explain an API or network failure.
            st.error(f"Unable to generate a response: {error}")
