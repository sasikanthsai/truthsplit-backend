import json
import re


def clean_json_response(response: str) -> str:
    """
    Remove common Markdown formatting and extract
    the JSON object from an AI response.
    """

    if not response:
        raise ValueError("Empty AI response.")

    cleaned = response.strip()

    # Remove Markdown code fences
    cleaned = re.sub(
        r"^```(?:json)?\s*",
        "",
        cleaned,
        flags=re.IGNORECASE
    )

    cleaned = re.sub(
        r"\s*```$",
        "",
        cleaned
    )

    cleaned = cleaned.strip()

    # Find first JSON object
    first_brace = cleaned.find("{")
    last_brace = cleaned.rfind("}")

    if first_brace != -1 and last_brace != -1:

        cleaned = cleaned[
            first_brace:last_brace + 1
        ]

    return cleaned.strip()


def parse_json_response(response: str) -> dict:
    """
    Safely parse an AI response into a Python dictionary.
    """

    cleaned = clean_json_response(response)

    try:

        result = json.loads(cleaned)

    except json.JSONDecodeError as error:

        raise ValueError(
            f"Invalid JSON returned by AI: {error}"
        )

    if not isinstance(result, dict):

        raise ValueError(
            "AI response must be a JSON object."
        )

    return result


def validate_required_fields(
    data: dict,
    required_fields: list
) -> dict:
    """
    Ensure required fields exist.
    Missing fields are automatically added.
    """

    for field in required_fields:

        if field not in data:

            data[field] = "Not clearly stated"

    return data


def ensure_list_fields(
    data: dict,
    list_fields: list
) -> dict:
    """
    Ensure selected fields are lists.
    """

    for field in list_fields:

        if field not in data:

            data[field] = []

        elif not isinstance(data[field], list):

            data[field] = [
                str(data[field])
            ]

    return data