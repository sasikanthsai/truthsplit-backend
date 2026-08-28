import json

from app.services.llm_service import ask_llm
from app.services.json_service import parse_json_response


def safe_json(data, max_chars=12000):
    """
    Convert data to JSON and prevent the prompt from becoming too large.
    """
    try:
        text = json.dumps(data, indent=2, default=str)

        if len(text) > max_chars:
            return (
                text[:max_chars]
                + "\n\n[Content truncated for reliability analysis]"
            )

        return text

    except Exception as error:

        print(f"JSON conversion error: {error}")

        return str(data)[:max_chars]


def get_default_reliability():
    return {
        "evidence_strength": "insufficient_information",
        "methodology_assessment": "Not clearly stated",
        "evidence_assessment": "Not clearly stated",
        "limitations_assessment": "Not clearly stated",
        "overall_reason": "Not clearly stated"
    }


def assess_reliability(
    paper_a: dict,
    paper_b: dict,
    contradiction_result: dict,
    investigation_result: dict
) -> dict:

    print("\n" + "=" * 70)
    print("STARTING EVIDENCE AND RELIABILITY AGENT")
    print("=" * 70)

    try:

        paper_a_json = safe_json(paper_a, 8000)
        paper_b_json = safe_json(paper_b, 8000)
        contradiction_json = safe_json(
            contradiction_result,
            6000
        )
        investigation_json = safe_json(
            investigation_result,
            6000
        )

        prompt = f"""
You are the Evidence and Reliability Agent in an
Agentic AI research system called TruthSplit.

Evaluate how strongly the conclusions of two research
papers are supported.

Do NOT decide that either paper is absolutely true or false.

Evaluate:

- Methodology appropriateness
- Strength of evidence
- Scope and population relevance
- Clarity of research question
- Main findings
- Reported limitations
- Whether conclusions are proportional to evidence

For each paper, evidence_strength MUST be exactly one of:

- strong
- moderate
- limited
- insufficient_information

Return ONLY valid JSON.

Use exactly this structure:

{{
    "paper_a_reliability": {{
        "evidence_strength": "",
        "methodology_assessment": "",
        "evidence_assessment": "",
        "limitations_assessment": "",
        "overall_reason": ""
    }},
    "paper_b_reliability": {{
        "evidence_strength": "",
        "methodology_assessment": "",
        "evidence_assessment": "",
        "limitations_assessment": "",
        "overall_reason": ""
    }},
    "comparative_assessment": "",
    "stronger_current_support": "",
    "reason_for_comparison": "",
    "caution": "",
    "confidence": 0
}}

Rules:

1. Use only the information provided below.
2. Do not invent evidence.
3. Do not declare absolute truth.
4. Stronger support does not mean absolute truth.
5. If information is missing, explicitly state it.
6. confidence must be an integer between 0 and 100.
7. Return JSON only.
8. Do not include markdown or explanations outside JSON.

PAPER A:
{paper_a_json}

PAPER B:
{paper_b_json}

CONTRADICTION ANALYSIS:
{contradiction_json}

INVESTIGATION ANALYSIS:
{investigation_json}
"""

        print("\nSending reliability analysis request to LLM...")
        print(
            f"Reliability prompt size: "
            f"{len(prompt):,} characters"
        )

        response = ask_llm(prompt)

        print("LLM reliability response received.")

        result = parse_json_response(response)

        if not isinstance(result, dict):

            raise ValueError(
                "Reliability Agent returned invalid JSON data."
            )

        default_reliability = get_default_reliability()

        # ==========================================
        # VALIDATE PAPER A
        # ==========================================

        if (
            "paper_a_reliability" not in result
            or not isinstance(
                result["paper_a_reliability"],
                dict
            )
        ):

            result["paper_a_reliability"] = (
                default_reliability.copy()
            )

        # ==========================================
        # VALIDATE PAPER B
        # ==========================================

        if (
            "paper_b_reliability" not in result
            or not isinstance(
                result["paper_b_reliability"],
                dict
            )
        ):

            result["paper_b_reliability"] = (
                default_reliability.copy()
            )

        # ==========================================
        # FILL MISSING FIELDS
        # ==========================================

        for paper_key in [
            "paper_a_reliability",
            "paper_b_reliability"
        ]:

            for key, value in (
                default_reliability.items()
            ):

                if key not in result[paper_key]:

                    result[paper_key][key] = value

        # ==========================================
        # VALIDATE EVIDENCE STRENGTH
        # ==========================================

        allowed_strengths = [
            "strong",
            "moderate",
            "limited",
            "insufficient_information"
        ]

        for paper_key in [
            "paper_a_reliability",
            "paper_b_reliability"
        ]:

            strength = result[
                paper_key
            ].get("evidence_strength")

            if strength not in allowed_strengths:

                result[
                    paper_key
                ]["evidence_strength"] = (
                    "insufficient_information"
                )

        # ==========================================
        # REQUIRED TOP LEVEL FIELDS
        # ==========================================

        required_fields = [
            "comparative_assessment",
            "stronger_current_support",
            "reason_for_comparison",
            "caution"
        ]

        for field in required_fields:

            if field not in result:

                result[field] = "Not clearly stated"

        # ==========================================
        # CONFIDENCE VALIDATION
        # ==========================================

        try:

            confidence = int(
                result.get("confidence", 0)
            )

            confidence = max(
                0,
                min(100, confidence)
            )

        except Exception:

            confidence = 0

        result["confidence"] = confidence

        print(
            "\nEvidence and reliability assessment "
            "completed successfully."
        )

        print("=" * 70)

        return result

    except Exception as error:

        print("\n" + "=" * 70)
        print("RELIABILITY AGENT ERROR")
        print("=" * 70)

        print(
            f"Error Type: {type(error).__name__}"
        )

        print(
            f"Error Message: {str(error)}"
        )

        print("=" * 70)

        return {
            "error": str(error),

            "paper_a_reliability": (
                get_default_reliability()
            ),

            "paper_b_reliability": (
                get_default_reliability()
            ),

            "comparative_assessment":
                "Reliability analysis could not be completed.",

            "stronger_current_support":
                "insufficient_information",

            "reason_for_comparison":
                "Reliability analysis failed.",

            "caution":
                "The reliability assessment could not be completed.",

            "confidence": 0
        }