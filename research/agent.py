import json
from django.conf import settings
from django.utils import timezone

from .models import ResearchSession
from .tools import CodebaseTools
from .llm import generate_text
from .fallback import keyword_fallback_answer

SYSTEM_PROMPT = """
You are a codebase research agent.

Your job:
1. Answer technical questions about a repository.
2. Use tools before answering.
3. Save important findings using save_finding.
4. Provide final answer with file paths, function names, and line numbers when available.

Available tools and exact arguments:

1. list_files
Arguments:
{
  "path": ""
}

2. read_file
Arguments:
{
  "path": "relative/file/path.py"
}

3. search_code
Arguments:
{
  "query": "text or symbol to search",
  "path": ""
}

4. save_finding
Arguments:
{
  "file_path": "relative/file/path.py",
  "note": "important observation",
  "function_name": "",
  "start_line": null,
  "end_line": null
}

5. get_previous_findings
Arguments:
{}

Rules:
- Return valid JSON only.
- Do not invent files, functions, or line numbers.
- Use search_code before read_file when you are unsure where to look.
- Prefer searching for class names, function names, and framework-specific terms.
- Before final_answer, you must save at least one finding using save_finding.
- A final_answer without saved findings is invalid.
- When you find a relevant file, read that file before answering.
- Finish only after you have enough evidence.

For implementation-location questions, search for:
- class names
- function names
- method definitions using "def "
- important keywords from the question

To call a tool:
{
  "type": "tool_call",
  "tool_name": "search_code",
  "arguments": {
    "query": "route",
    "path": ""
  }
}

To finish:
{
  "type": "final_answer",
  "answer": "Your clear answer with references..."
}
"""


def extract_json(text: str) -> dict:
    text = text.strip()

    if text.startswith("```json"):
        text = text.replace("```json", "").replace("```", "").strip()
    elif text.startswith("```"):
        text = text.replace("```", "").strip()

    return json.loads(text)


def run_research_agent(session_id: int) -> ResearchSession:
    session = ResearchSession.objects.get(id=session_id)
    session.status = "running"
    session.save(update_fields=["status"])

    tools = CodebaseTools(session)

    history = [
        f"Repository: {session.repository.url}",
        f"Question: {session.question}",
    ]

    try:
        for step in range(settings.MAX_AGENT_STEPS):
            prompt = f"""
{SYSTEM_PROMPT}

Conversation/history so far:
{chr(10).join(history)}

Current step: {step + 1}

Return the next JSON action.
"""

            raw_response = generate_text(prompt)

            try:
                action = extract_json(raw_response)
            except Exception:
                history.append(
                    "Model returned invalid JSON. Ask again with stricter instruction."
                )
                continue

            if action.get("type") == "tool_call":
                tool_name = action.get("tool_name")
                arguments = action.get("arguments", {})

                tool_result = tools.run_tool(tool_name, arguments)

                history.append(f"Tool called: {tool_name}")
                history.append(f"Arguments: {json.dumps(arguments)}")
                history.append(f"Result:\n{tool_result[:4000]}")

            elif action.get("type") == "final_answer":
                session.final_answer = action.get("answer", "")
                session.status = "completed"
                session.completed_at = timezone.now()
                session.save()
                return session

        # Fallback final answer after max steps
        final_prompt = f"""
The agent reached the maximum step limit.

Create the best possible final answer using this history.
Include file references and mention any uncertainty.

History:
{chr(10).join(history)}
"""
        session.final_answer = generate_text(final_prompt)
        session.status = "completed"
        session.completed_at = timezone.now()
        session.save()
        return session

    except Exception as exc:
        error_text = str(exc)

        if "429" in error_text or "RESOURCE_EXHAUSTED" in error_text:
            session.final_answer = keyword_fallback_answer(session)
            session.status = "completed"
            session.error_message = (
                "Gemini quota was exhausted, so fallback keyword research was used. "
                f"Original error: {error_text}"
            )
            session.completed_at = timezone.now()
            session.save()
            return session

        session.status = "failed"
        session.error_message = error_text
        session.completed_at = timezone.now()
        session.save()
        return session
