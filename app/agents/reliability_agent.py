import json

from app.services.llm_service import ask_llm
from app.services.json_service import parse_json_response


def assess_reliability(
    paper_a: dict,
    paper_b: dict,
    contradiction_result: dict,
    investigation_result: dict
) -> dict:
    """
    Assess the reliability and evidence strength of both papers.
    """

    prompt = f"""
You are the Evidence and Reliability Agent in an
Agentic AI research system called TruthSplit.

Evaluate how strongly the conclusions of two research
papers are supported.

You MUST NOT decide that one paper is absolutely true
or false.

Consider:

- Methodology appropriateness
- Strength of evidence
- Scope and population relevance
- Clarity of research question
- Main findings
- Reported limitations
- Whether conclusions are proportional to evidence

For each paper, evidence_strength must be exactly one of:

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

1. Use only provided information.
2. Do not invent evidence.
3. Do not declare absolute truth.
4. Stronger support does not mean absolute truth.
5. If information is missing, state it.
6. confidence must be between 0 and 100.
7. Return JSON only.

PAPER A:

{json.dumps(paper_a, indent=2)}

PAPER B:

{json.dumps(paper_b, indent=2)}

CONTRADICTION ANALYSIS:

{json.dumps(contradiction_result, indent=2)}

INVESTIGATION ANALYSIS:

{json.dumps(investigation_result, indent=2)}
"""

    print("\nStarting Evidence and Reliability Agent...")

    try:

        response = ask_llm(prompt)

        result = parse_json_response(response)

        default_reliability = {
            "evidence_strength":
                "insufficient_information",

            "methodology_assessment":
                "Not clearly stated",

            "evidence_assessment":
                "Not clearly stated",

            "limitations_assessment":
                "Not clearly stated",

            "overall_reason":
                "Not clearly stated"
        }

        if "paper_a_reliability" not in result:
            result["paper_a_reliability"] = (
                default_reliability.copy()
            )

        if "paper_b_reliability" not in result:
            result["paper_b_reliability"] = (
                default_reliability.copy()
            )

        for paper_key in [
            "paper_a_reliability",
            "paper_b_reliability"
        ]:

            for key, value in (
                default_reliability.items()
            ):

                if key not in result[paper_key]:
                    result[paper_key][key] = value

        required_fields = [
            "comparative_assessment",
            "stronger_current_support",
            "reason_for_comparison",
            "caution"
        ]

        for field in required_fields:

            if field not in result:
                result[field] = "Not clearly stated"

        if "confidence" not in result:
            result["confidence"] = 0

        print(
            "Evidence and reliability assessment completed."
        )

        return result

    except Exception as error:

        print(
            f"Reliability assessment failed: {error}"
        )

        return {
            "error": str(error),

            "paper_a_reliability": {
                "evidence_strength":
                    "insufficient_information",

                "methodology_assessment":
                    "Not clearly stated",

                "evidence_assessment":
                    "Not clearly stated",

                "limitations_assessment":
                    "Not clearly stated",

                "overall_reason":
                    "Analysis unavailable"
            },

            "paper_b_reliability": {
                "evidence_strength":
                    "insufficient_information",

                "methodology_assessment":
                    "Not clearly stated",

                "evidence_assessment":
                    "Not clearly stated",

                "limitations_assessment":
                    "Not clearly stated",

                "overall_reason":
                    "Analysis unavailable"
            },

            "comparative_assessment":
                "Analysis unavailable",

            "stronger_current_support":
                "insufficient_information",

            "reason_for_comparison":
                "Not clearly stated",

            "caution":
                "Reliability analysis failed.",

            "confidence": 0
        }