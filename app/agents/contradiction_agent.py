from app.services.llm_service import ask_llm
from app.services.json_service import parse_json_response


def detect_contradiction(
    paper_a: dict,
    paper_b: dict
) -> dict:
    """
    Compare two paper analyses and determine their
    relationship or possible contradiction.
    """

    prompt = f"""
You are the Contradiction Detection Agent in an advanced
Agentic AI research system called TruthSplit.

Your task is to compare two research papers based only on
their structured analyses.

Determine whether the papers:

- Support each other
- Partially agree
- Have different outcomes
- Have a direct contradiction
- Are unrelated

IMPORTANT:

Different conclusions do NOT automatically mean a contradiction.

A contradiction exists only when the papers make incompatible
claims about the same or substantially comparable research
question, population, variable, context, or outcome.

Return ONLY valid JSON.

Use exactly this structure:

{{
    "relationship": "",
    "contradiction_detected": false,
    "summary": "",
    "paper_a_position": "",
    "paper_b_position": "",
    "reasoning": [],
    "confidence": 0
}}

Rules:

1. Use only the provided analyses.
2. Do not invent information.
3. relationship must be one of:
   "supports",
   "partial_agreement",
   "different_outcomes",
   "direct_contradiction",
   "unrelated"
4. reasoning must be a JSON array.
5. confidence must be between 0 and 100.
6. Return JSON only.
7. Do not use Markdown.

PAPER A ANALYSIS:

{paper_a}

PAPER B ANALYSIS:

{paper_b}
"""

    print("\nStarting Contradiction Detection Agent...")

    try:

        response = ask_llm(prompt)

        result = parse_json_response(response)

        # Default values if fields are missing
        if "relationship" not in result:
            result["relationship"] = "unrelated"

        if "contradiction_detected" not in result:
            result["contradiction_detected"] = False

        if "summary" not in result:
            result["summary"] = "Not clearly stated"

        if "paper_a_position" not in result:
            result["paper_a_position"] = "Not clearly stated"

        if "paper_b_position" not in result:
            result["paper_b_position"] = "Not clearly stated"

        if "reasoning" not in result:
            result["reasoning"] = []

        if not isinstance(result["reasoning"], list):
            result["reasoning"] = [
                str(result["reasoning"])
            ]

        if "confidence" not in result:
            result["confidence"] = 0

        print(
            "Contradiction analysis completed successfully."
        )

        return result

    except Exception as error:

        print(
            f"Contradiction analysis failed: {error}"
        )

        return {
            "error": str(error),
            "relationship": "unrelated",
            "contradiction_detected": False,
            "summary": "Analysis unavailable",
            "paper_a_position": "Not clearly stated",
            "paper_b_position": "Not clearly stated",
            "reasoning": [],
            "confidence": 0
        }