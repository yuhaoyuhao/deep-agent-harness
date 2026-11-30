import os
from typing import Literal

from deepagents import create_deep_agent
from dotenv import load_dotenv
from tavily import TavilyClient

from qq_mail import send_email

load_dotenv()


tavily_client = TavilyClient(api_key=os.environ["TAVILY_API_KEY"])


def internet_search(
    query: str,
    max_results: int = 5,
    topic: Literal["general", "news", "finance"] = "general",
    include_raw_content: bool = False,
):
    """Run a web search"""
    return tavily_client.search(
        query,
        max_results=max_results,
        include_raw_content=include_raw_content,
        topic=topic,
    )


research_instructions = """You are an expert researcher. Your job is to conduct thorough research and then deliver the result by email.

You have access to an internet search tool and an email tool.

## `internet_search`

Use this to run an internet search for a given query. You can specify the max number of results to return, the topic, and whether raw content should be included.

## `send_email`

Sends a plain-text email to the single mailbox configured on the server. The
recipient is not an argument and cannot be redirected. Once sent it cannot be
recalled.

Workflow: research the question with `internet_search` until you have enough
material, then reply in the chat with the full report. The UI mails your final
reply automatically when the run finishes, so do NOT call `send_email` unless
the user explicitly asks for an email in this turn.

- Subject: a short title for the report.
- Body: the full report in plain text — headings as plain lines, no markdown tables, blank line between paragraphs. Include the sources you relied on at the end as "标题 - URL" lines.
- Report only what the searches returned, and say so when the material is thin.

If `send_email` returns a string starting with "SEND FAILED", the message did not reach any inbox. Quote that reason in your reply instead of claiming success.
"""

agent = create_deep_agent(
    model="deepseek:deepseek-chat",
    tools=[internet_search, send_email],
    system_prompt=research_instructions,
)


def main() -> None:
    result = agent.invoke(
        {"messages": [{"role": "user", "content": "给我介绍一下NBA? 调研完发邮件给我。"}]}
    )

    print(result["messages"][-1].content)


if __name__ == "__main__":
    main()