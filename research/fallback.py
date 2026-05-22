from .tools import CodebaseTools


def keyword_fallback_answer(session):
    tools = CodebaseTools(session)

    question = session.question.lower()

    if "routing" in question or "route" in question:
        search_terms = [
            "add_url_rule",
            "route",
            "url_map",
            "dispatch_request",
            "full_dispatch_request",
        ]
    elif "signing" in question:
        search_terms = [
            "sign",
            "unsign",
            "Signer",
            "dumps",
            "loads",
        ]
    elif "command" in question or "parsing" in question:
        search_terms = [
            "parse_args",
            "Command",
            "main",
            "invoke",
        ]
    else:
        search_terms = question.split()[:5]

    collected = []

    for term in search_terms:
        result = tools.search_code(term)
        if result and "No matches found" not in result:
            collected.append(f"Search term: {term}\n{result}")

    if not collected:
        return (
            "I could not generate an LLM answer because the model quota was exhausted, "
            "and keyword search did not find strong matches."
        )

    evidence = "\n\n".join(collected[:3])

    tools.save_finding(
        file_path="multiple files",
        note="Fallback keyword search found relevant code references because LLM quota was exhausted.",
    )

    return f"""
LLM quota was exhausted, so this answer was generated using deterministic keyword search.

Relevant code references found:

{evidence}

Summary:
The likely implementation area is shown in the references above. Review the listed files and line numbers for the exact implementation path.
""".strip()
