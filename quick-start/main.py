import urllib.request
import urllib.error

from dotenv import dotenv_values
from langchain.tools import tool
from langchain.chat_models import init_chat_model
from langgraph.checkpoint.memory import InMemorySaver
from langchain.agents import create_agent

config = dotenv_values(".env")

SYSTEM_PROMPT = """You are a literary data assistant.

## Capabilities

- `fetch_text_from_url`: loads document text from a URL into the conversation.
Do not guess line counts or positions—ground them in tool results from the saved file."""

@tool(description="Fetch the document from URL")
def fetch_text_from_url(url: str) -> str:
    req = urllib.request.Request(
        url,
        headers={"User-Agent": "Mozilla/5.0 (compatible; quickstart-research/1.0)"},
    )
    try:
       with urllib.request.urlopen(req) as response:
           raw = response.read()
    except urllib.error.URLError as exc:
        return f"Unable to fetch text from URL: {exc}"
    return raw.decode("utf-8", errors="replace")

model = init_chat_model(
    "openai:gpt-4o-mini",
    api_key=config["OPENAI_API_KEY"],
    temperature=0.5,
    timeout=200,
    max_tokens=10000, # Model gpt-4o-mini supports up to 16,384 output tokens.
)

checkpointer = InMemorySaver()

agent = create_agent(
    model=model,
    tools=[fetch_text_from_url],
    system_prompt=SYSTEM_PROMPT,
    checkpointer=checkpointer,
)


content = f"""Project Gutenberg hosts a full plain-text copy of F. Scott Fitzgerald's The Great Gatsby.
URL: https://www.gutenberg.org/files/64317/64317-0.txt

Answer as much as you can:

1) How many lines in the complete Gutenberg file contain the substring `Gatsby` (count lines, not occurrences within a line, each line ends with a line break).
2) The 1-based line number of the first line in the file that contains `Daisy`.
3) A two-sentence neutral synopsis.

Do your best on (1) and (2). If at any point you realize you cannot **verify** an exact answer with
your available tools and reasoning, do not fabricate numbers: use `null` for that field and spell out
the limitation in `how_you_computed_counts`. If you encounter any errors please report what the error was and what the error message was."""

print("Victor learning agent, Runing create-agent...", flush=True)

response = agent.invoke(
    {"messages": [{"role": "user", "content": content}]},
    config={"configurable": {"thread_id": "1"}},
)

print("\ncreate_agent:")
print(response["messages"][-1].content_blocks)
print("\ncreate_deep_agent:")