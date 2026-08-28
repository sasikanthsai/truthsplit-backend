import json

from app.services.llm_service import ask_llm
from app.services.json_service import parse_json_response


def investigate_difference(
    paper_a: dict,
    paper_b: dict,
    contradiction_result: dict
) -> dict:
    """
    Investigate why two research papers have different
    or contradictory conclusions.
    """

    prompt = f"""
You are the Investigation Agent in an Agentic AI research
system called TruthSplit.

Your task is to investigate WHY two research papers have
different conclusions or potentially contradictory findings.

You are given:

1. Structured analysis of Paper A
2. Structured analysis of Paper B
3. The result from the Contradiction Detection Agent

Investigate:

- Research question differences
- Scope differences
- Population differences
- Methodology differences
- Variable differences
- Time or historical context differences
- Evidence differences
- Outcome measurement differences
- Definition differences
- Limitations

Do not assume that different conclusions automatically
mean a contradiction.

Return ONLY valid JSON.

Use exactly this structure:

{{
    "investigation_required": true,
    "root_cause": "",
    "scope_difference": "",
    "methodology_difference": "",
    "population_difference": "",
    "variable_difference": "",
    "time_context_difference": "",
    "evidence_difference": "",
    "limitations_impact": "",
    "key_explanation": "",
    "investigation_points": [],
    "final_interpretation": "",
    "confidence": 0
}}

Rules:

1. Use ONLY provided information.
2. Do NOT invent information.
3. If something cannot be determined, use
   "Not clearly stated".
4. investigation_points must be a JSON array.
5. confidence must be between 0 and 100.
6. Be scientifically neutral.
7. Return JSON only.
8. Do not use Markdown.

PAPER A ANALYSIS:

{json.dumps(paper_a, indent=2)}

PAPER B ANALYSIS:

{json.dumps(paper_b, indent=2)}

CONTRADICTION ANALYSIS:

{json.dumps(contradiction_result, indent=2)}
"""

    print("\nStarting Investigation Agent...")

    try:

        response = ask_llm(prompt)

        result = parse_json_response(response)

        required_fields = [
            "investigation_required",
            "root_cause",
            "scope_difference",
            "methodology_difference",
            "population_difference",
            "variable_difference",
            "time_context_difference",
            "evidence_difference",
            "limitations_impact",
            "key_explanation",
            "final_interpretation",
            "confidence"
        ]

        for field in required_fields:

            if field not in result:

                if field == "investigation_required":
                    result[field] = True

                elif field == "confidence":
                    result[field] = 0

                else:
                    result[field] = "Not clearly stated"

        if "investigation_points" not in result:
            result["investigation_points"] = []

        if not isinstance(
            result["investigation_points"],
            list
        ):
            result["investigation_points"] = [
                str(result["investigation_points"])
            ]

        print(
            "Investigation completed successfully."
        )

        return result

    except Exception as error:

        print(
            f"Investigation failed: {error}"
        )

        return {
            "error": str(error),
            "investigation_required": True,
            "root_cause": "Not clearly stated",
            "scope_difference": "Not clearly stated",
            "methodology_difference": "Not clearly stated",
            "population_difference": "Not clearly stated",
            "variable_difference": "Not clearly stated",
            "time_context_difference": "Not clearly stated",
            "evidence_difference": "Not clearly stated",
            "limitations_impact": "Not clearly stated",
            "key_explanation": "Analysis unavailable",
            "investigation_points": [],
            "final_interpretation": "Analysis unavailable",
            "confidence": 0
        }