import re


def clean_text(text: str) -> str:
    """
    Clean unnecessary whitespace from extracted PDF text.
    """

    text = text.replace("\x00", " ")

    # Replace multiple spaces with one space
    text = re.sub(r"[ \t]+", " ", text)

    # Replace many empty lines with fewer empty lines
    text = re.sub(r"\n{3,}", "\n\n", text)

    return text.strip()


def find_section_positions(text: str) -> list:
    """
    Find important research paper sections.
    """

    section_patterns = [
        "abstract",
        "introduction",
        "background",
        "literature review",
        "related work",
        "materials and methods",
        "methods",
        "methodology",
        "results",
        "findings",
        "discussion",
        "conclusion",
        "conclusions",
        "limitations",
        "future work",
        "references"
    ]

    positions = []

    for section in section_patterns:

        pattern = (
            r"(?im)^[ \t]*"
            r"(?:\d+[\.\)]?\s*)?"
            + re.escape(section)
            + r"[ \t]*$"
        )

        matches = list(
            re.finditer(pattern, text)
        )

        for match in matches:

            positions.append({
                "section": section,
                "start": match.start()
            })

    return sorted(
        positions,
        key=lambda item: item["start"]
    )


def extract_sections(
    text: str
) -> dict:
    """
    Extract important sections from the paper.
    """

    sections = {}

    positions = find_section_positions(text)

    if not positions:
        return {
            "full_text": text
        }

    for index, current in enumerate(positions):

        section_name = current["section"]
        start = current["start"]

        if index + 1 < len(positions):

            end = positions[index + 1]["start"]

        else:

            end = len(text)

        section_text = text[start:end].strip()

        # Keep only meaningful sections
        if len(section_text) > 100:

            sections[section_name] = section_text

    return sections


def limit_section(
    text: str,
    max_chars: int
) -> str:
    """
    Limit section length without crashing.
    """

    if len(text) <= max_chars:
        return text

    return text[:max_chars]


def prepare_paper_for_analysis(
    paper_text: str
) -> str:
    """
    Intelligently prepare the entire research paper
    for LLM analysis.

    Priority sections receive more attention.
    """

    cleaned_text = clean_text(paper_text)

    sections = extract_sections(cleaned_text)

    print(
        f"\nOriginal paper size: "
        f"{len(cleaned_text):,} characters"
    )

    selected_parts = []

    priority_sections = [

        ("abstract", 5000),

        ("introduction", 6000),

        ("background", 4000),

        ("literature review", 4000),

        ("related work", 4000),

        ("methods", 8000),

        ("methodology", 8000),

        ("materials and methods", 8000),

        ("results", 10000),

        ("findings", 8000),

        ("discussion", 10000),

        ("conclusion", 6000),

        ("conclusions", 6000),

        ("limitations", 5000),

        ("future work", 4000)
    ]

    used_sections = set()

    for section_name, max_chars in priority_sections:

        if section_name in sections:

            section_text = limit_section(
                sections[section_name],
                max_chars
            )

            selected_parts.append(
                f"\n\n===== {section_name.upper()} =====\n"
                f"{section_text}"
            )

            used_sections.add(section_name)

    # If no useful sections were found,
    # use the complete text with a reasonable limit.
    if not selected_parts:

        print(
            "No standard sections detected. "
            "Using paper text directly."
        )

        return limit_section(
            cleaned_text,
            30000
        )

    prepared_text = "".join(
        selected_parts
    )

    # Safety limit for API request size
    MAX_TOTAL_CHARS = 50000

    if len(prepared_text) > MAX_TOTAL_CHARS:

        prepared_text = prepared_text[
            :MAX_TOTAL_CHARS
        ]

    print(
        f"Prepared analysis size: "
        f"{len(prepared_text):,} characters"
    )

    print(
        "Sections used: "
        + ", ".join(used_sections)
    )

    return prepared_text