# Operating-system helpers are used to read environment variables.
import os

# dotenv loads variables from the local .env file.
import dotenv

# OpenAI's Python client is used because Groq provides an OpenAI-compatible API.
from openai import OpenAI

# Load OPENAI_API_KEY from the project .env file.
dotenv.load_dotenv()


class ChatBot:
    """Manage the AI client, conversation history, and token usage."""

    def __init__(self):
        # Read and clean the API key from the environment.
        api_key = os.getenv("OPENAI_API_KEY", "").strip()

        # Stop initialization if the key is missing or still uses the placeholder.
        if not api_key or api_key == "your_new_api_key":
            raise ValueError(
                "OPENAI_API_KEY is missing. Add your new Groq API key to the .env file."
            )

        # Configure the client for Groq's OpenAI-compatible endpoint.
        self.llm = OpenAI(
            api_key=api_key,
            base_url="https://api.groq.com/openai/v1",
        )

        # Store the model name in one place for easy replacement later.
        self.model = "openai/gpt-oss-20b"

        # Store user and assistant messages so the model can remember context.
        self.conversation_history = []

        # Track the total tokens used during this chat session.
        self.cumulative_tokens = 0

    def bot(self, message):
        """Send one message to the model and return the response with token usage."""

        # Add the user's message to conversation history before sending the request.
        self.conversation_history.append({"role": "user", "content": message})

        # Send the conversation to the chat-completion API.
        llm_response = self.llm.chat.completions.create(
            model=self.model,
            messages=[
                # Give the model a default behavior for every response.
                {"role": "system", "content": "You are a helpful assistant."},
                # Expand the stored conversation into individual message dictionaries.
                *self.conversation_history,
            ],
            temperature=1,
            max_completion_tokens=2048,
            top_p=1,
            reasoning_effort="medium",
            stream=False,
            stop=None,
        )

        # Extract the text from the first generated completion.
        answer = llm_response.choices[0].message.content

        # Save the assistant's response for later context in the conversation.
        self.conversation_history.append({"role": "assistant", "content": answer})

        # Read prompt, completion, and total token counts from the API response.
        prompt_tokens, completion_tokens, total_tokens = self.calculate_tokens(llm_response)

        # Add this response's total to the cumulative conversation usage.
        self.cumulative_tokens += total_tokens

        # Return the answer and separate token details to the caller.
        return answer, prompt_tokens, completion_tokens, total_tokens

    @staticmethod
    def calculate_tokens(llm_response):
        """Safely extract token usage from an API response."""

        # Some API responses may not include usage information.
        usage = llm_response.usage

        if usage is None:
            return 0, 0, 0

        # getattr prevents an error if a usage field is unavailable.
        return (
            getattr(usage, "prompt_tokens", 0),
            getattr(usage, "completion_tokens", 0),
            getattr(usage, "total_tokens", 0),
        )

    def chat_loop(self):
        """Run an interactive chat session in the terminal."""

        print("Chatbot ready! Type 'exit' or 'quit' to stop.")

        # Keep asking for messages until the user chooses to exit.
        while True:
            # Remove surrounding whitespace and strip a trailing newline from input.
            message = input("You: ").strip()

            # Accept either exit command regardless of letter casing.
            if message.lower() in {"exit", "quit"}:
                print("Goodbye!")
                break

            # Ignore an empty prompt instead of calling the API.
            if not message:
                continue

            try:
                # Ask the chatbot to process the message and collect usage values.
                answer, prompt_tokens, completion_tokens, response_tokens = self.bot(message)

                print(f"Bot: {answer}")

                # Display per-response usage and total usage for the session.
                print(
                    "Tokens - "
                    f"Prompt: {prompt_tokens}, "
                    f"Completion: {completion_tokens}, "
                    f"Response: {response_tokens}, "
                    f"Conversation: {self.cumulative_tokens}"
                )
            except Exception as error:
                # Keep the terminal loop running if one API request fails.
                print(f"Error: {error}")

def main():
    """Create a chatbot and start the terminal interface."""

    chatbot = ChatBot()
    chatbot.chat_loop()


# Run main only when this file is executed directly with Python.
# Imported modules such as app.py can reuse ChatBot without opening terminal chat.
if __name__ == "__main__":
    main()