from app.services.llm_service import ask_llm

from app.services.paper_processing_service import (
    prepare_paper_for_analysis
)

from app.services.json_service import (
    parse_json_response,
    validate_required_fields,
    ensure_list_fields
)


def analyze_paper(
    paper_text: str
) -> dict:

    print(
        "\nPreparing full paper for intelligent analysis..."
    )

    prepared_text = prepare_paper_for_analysis(
        paper_text
    )

    prompt = f"""
You are the Paper Analysis Agent in TruthSplit.

Analyze the research paper carefully.

Return ONLY valid JSON.

Use exactly this structure:

{{
    "title": "",
    "research_question": "",
    "main_claim": "",
    "methodology": "",
    "population_or_scope": "",
    "key_variables": [],
    "main_findings": [],
    "limitations": []
}}

Rules:

- Use only information from the paper.
- Do not invent information.
- If unavailable, use "Not clearly stated".
- Arrays must contain concise strings.
- Return JSON only.

RESEARCH PAPER:

{prepared_text}
"""

    try:

        response = ask_llm(prompt)

        result = parse_json_response(response)

        result = validate_required_fields(
            result,
            [
                "title",
                "research_question",
                "main_claim",
                "methodology",
                "population_or_scope"
            ]
        )

        result = ensure_list_fields(
            result,
            [
                "key_variables",
                "main_findings",
                "limitations"
            ]
        )

        print(
            "Paper analysis validated successfully."
        )

        return result

    except Exception as error:

        print(
            f"Paper analysis failed: {error}"
        )

        return {
            "error": str(error),
            "title": "Analysis unavailable",
            "research_question": "Not clearly stated",
            "main_claim": "Not clearly stated",
            "methodology": "Not clearly stated",
            "population_or_scope": "Not clearly stated",
            "key_variables": [],
            "main_findings": [],
            "limitations": []
        }