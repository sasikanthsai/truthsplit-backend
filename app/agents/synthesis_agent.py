import json

from app.services.llm_service import ask_llm
from app.services.json_service import parse_json_response


# ==================================================
# SAFE JSON CONVERSION
# ==================================================

def safe_json(data, max_chars=8000):
    """
    Convert data into JSON while preventing the final
    synthesis prompt from becoming excessively large.
    """

    try:

        text = json.dumps(
            data,
            indent=2,
            default=str
        )

        if len(text) > max_chars:

            return (
                text[:max_chars]
                + "\n\n[Content truncated for final synthesis]"
            )

        return text

    except Exception as error:

        print(
            f"Safe JSON conversion failed: {error}"
        )

        return str(data)[:max_chars]


# ==================================================
# DEFAULT FINAL SYNTHESIS
# ==================================================

def get_default_synthesis():

    return {

        "executive_summary":
            "The final synthesis could not be completed.",

        "relationship_between_papers":
            "Insufficient information to determine.",

        "contradiction_detected":
            False,

        "what_papers_agree_on": [],

        "what_papers_differ_on": [],

        "why_they_differ": [],

        "evidence_interpretation":
            "Insufficient information available.",

        "research_gap":
            "No reliable research gap could be determined.",

        "recommended_next_investigation": [],

        "final_conclusion":
            "The available agent analyses could not be fully synthesized.",

        "confidence": 0
    }


# ==================================================
# VALIDATE FINAL SYNTHESIS
# ==================================================

def validate_synthesis(result):

    if not isinstance(result, dict):

        raise ValueError(
            "Final Synthesis Agent returned invalid data."
        )

    if result.get("error"):

        raise ValueError(
            str(result.get("error"))
        )

    default_result = get_default_synthesis()

    # Fill missing fields
    for key, value in default_result.items():

        if key not in result:

            result[key] = value

    # Validate boolean
    contradiction = result.get(
        "contradiction_detected"
    )

    if not isinstance(contradiction, bool):

        if str(contradiction).lower() in [
            "true",
            "yes",
            "1"
        ]:

            result[
                "contradiction_detected"
            ] = True

        else:

            result[
                "contradiction_detected"
            ] = False

    # Validate arrays
    array_fields = [

        "what_papers_agree_on",

        "what_papers_differ_on",

        "why_they_differ",

        "recommended_next_investigation"
    ]

    for field in array_fields:

        if not isinstance(
            result.get(field),
            list
        ):

            value = result.get(field)

            if value:

                result[field] = [
                    str(value)
                ]

            else:

                result[field] = []

    # Validate confidence
    try:

        confidence = int(
            result.get(
                "confidence",
                0
            )
        )

    except (
        TypeError,
        ValueError
    ):

        confidence = 0

    result["confidence"] = max(
        0,
        min(100, confidence)
    )

    return result


# ==================================================
# FINAL SYNTHESIS AGENT
# ==================================================

def create_final_synthesis(
    paper_a: dict,
    paper_b: dict,
    contradiction_result: dict,
    investigation_result: dict,
    reliability_result: dict
) -> dict:

    print("\n" + "=" * 70)
    print("FINAL SYNTHESIS AGENT STARTED")
    print("=" * 70)

    try:

        # ==========================================
        # PREPARE DATA
        # ==========================================

        paper_a_json = safe_json(
            paper_a,
            6000
        )

        paper_b_json = safe_json(
            paper_b,
            6000
        )

        contradiction_json = safe_json(
            contradiction_result,
            5000
        )

        investigation_json = safe_json(
            investigation_result,
            5000
        )

        reliability_json = safe_json(
            reliability_result,
            5000
        )

        # ==========================================
        # BUILD PROMPT
        # ==========================================

        prompt = f"""
You are the Final Synthesis Agent in an Agentic AI
research system called TruthSplit.

Your task is to create a clear final scientific
interpretation using the outputs from multiple
specialized AI agents.

You receive:

1. Paper A analysis
2. Paper B analysis
3. Contradiction analysis
4. Investigation analysis
5. Evidence and reliability analysis

Your goal is to synthesize the findings without
inventing new information.

Return ONLY valid JSON.

Use EXACTLY this structure:

{{
    "executive_summary": "",
    "relationship_between_papers": "",
    "contradiction_detected": false,
    "what_papers_agree_on": [],
    "what_papers_differ_on": [],
    "why_they_differ": [],
    "evidence_interpretation": "",
    "research_gap": "",
    "recommended_next_investigation": [],
    "final_conclusion": "",
    "confidence": 0
}}

Rules:

1. Use ONLY information from the provided agent results.
2. Do NOT invent research findings.
3. Do NOT declare one paper absolutely true.
4. Distinguish contradictions from contextual differences.
5. If information is insufficient, clearly state that.
6. Arrays must contain concise strings.
7. confidence must be between 0 and 100.
8. Return JSON only.
9. Do not use Markdown.
10. Do not include text outside the JSON object.

PAPER A ANALYSIS:

{paper_a_json}

PAPER B ANALYSIS:

{paper_b_json}

CONTRADICTION ANALYSIS:

{contradiction_json}

INVESTIGATION ANALYSIS:

{investigation_json}

RELIABILITY ANALYSIS:

{reliability_json}
"""

        print(
            "\nSending Final Synthesis request to LLM..."
        )

        print(
            f"Final synthesis prompt size: "
            f"{len(prompt):,} characters"
        )

        # ==========================================
        # CALL LLM
        # ==========================================

        response = ask_llm(
            prompt
        )

        if not response:

            raise ValueError(
                "Final Synthesis Agent received an empty LLM response."
            )

        print(
            "Final Synthesis Agent received LLM response."
        )

        # ==========================================
        # PARSE JSON
        # ==========================================

        result = parse_json_response(
            response
        )

        # ==========================================
        # VALIDATE RESULT
        # ==========================================

        result = validate_synthesis(
            result
        )

        print("\nFinal synthesis completed successfully.")

        print(
            f"Final synthesis confidence: "
            f"{result['confidence']}"
        )

        print("=" * 70)
        print("FINAL SYNTHESIS AGENT COMPLETED")
        print("=" * 70)

        return result

    except Exception as error:

        print("\n" + "=" * 70)
        print("FINAL SYNTHESIS AGENT FAILED")
        print("=" * 70)

        print(
            f"Error Type: "
            f"{type(error).__name__}"
        )

        print(
            f"Error: {str(error)}"
        )

        print("=" * 70)

        return {

            "error": str(error),

            **get_default_synthesis()
        }