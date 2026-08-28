import json

from app.services.llm_service import ask_llm


def create_final_synthesis(
    paper_a: dict,
    paper_b: dict,
    contradiction_result: dict,
    investigation_result: dict,
    reliability_result: dict
) -> dict:
    """
    Create the final research comparison report by synthesizing
    the outputs of all previous agents.
    """

    prompt = f"""
You are the Final Synthesis Agent in an Agentic AI research
system called TruthSplit.

Your task is to create a clear final scientific interpretation
using the results from multiple AI agents.

You receive:

1. Paper A analysis
2. Paper B analysis
3. Contradiction analysis
4. Investigation analysis
5. Evidence and reliability analysis

Your goal is to synthesize the findings without inventing
new information.

Return ONLY valid JSON.

Use exactly this structure:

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
4. Distinguish between contradiction and contextual differences.
5. If information is insufficient, clearly state it.
6. Arrays must contain concise strings.
7. confidence must be between 0 and 100.
8. Return JSON only.
9. Do not use Markdown.

PAPER A ANALYSIS:

{json.dumps(paper_a, indent=2)}

PAPER B ANALYSIS:

{json.dumps(paper_b, indent=2)}

CONTRADICTION ANALYSIS:

{json.dumps(contradiction_result, indent=2)}

INVESTIGATION ANALYSIS:

{json.dumps(investigation_result, indent=2)}

RELIABILITY ANALYSIS:

{json.dumps(reliability_result, indent=2)}
"""

    print("\nStarting Final Synthesis Agent...")

    response = ask_llm(prompt)

    cleaned_response = response.strip()

    if cleaned_response.startswith("```json"):
        cleaned_response = cleaned_response[7:]

    elif cleaned_response.startswith("```"):
        cleaned_response = cleaned_response[3:]

    if cleaned_response.endswith("```"):
        cleaned_response = cleaned_response[:-3]

    cleaned_response = cleaned_response.strip()

    try:

        result = json.loads(cleaned_response)

        print("Final synthesis completed successfully.")

        return result

    except json.JSONDecodeError as error:

        print(f"Synthesis JSON parsing failed: {error}")

        return {
            "error": "AI did not return valid JSON",
            "raw_response": response
        }