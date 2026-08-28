import os
import time

from dotenv import load_dotenv
from google import genai


# ============================================================
# LOAD ENVIRONMENT VARIABLES
# ============================================================

load_dotenv()


# ============================================================
# GET GEMINI API KEY
# ============================================================

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

if not GEMINI_API_KEY:
    raise ValueError(
        "GEMINI_API_KEY was not found. "
        "Add GEMINI_API_KEY to your environment variables."
    )


# ============================================================
# CREATE GEMINI CLIENT
# ============================================================

client = genai.Client(
    api_key=GEMINI_API_KEY
)


# ============================================================
# AVAILABLE GEMINI MODELS
# ============================================================

# The API error from your deployed backend specifically
# recommends this model.

MODELS = [
    "gemini-3.6-flash"
]


# ============================================================
# ERROR DETECTION
# ============================================================

def is_quota_error(error) -> bool:
    """
    Check whether the error is caused by quota
    or rate limiting.
    """

    error_text = str(error).lower()

    quota_keywords = [
        "429",
        "resource_exhausted",
        "quota exceeded",
        "rate limit",
        "too many requests"
    ]

    return any(
        keyword in error_text
        for keyword in quota_keywords
    )


def is_model_error(error) -> bool:
    """
    Check whether the requested Gemini model
    is unavailable.
    """

    error_text = str(error).lower()

    model_keywords = [
        "404",
        "not found",
        "model not found",
        "unsupported model",
        "invalid model",
        "no longer available"
    ]

    return any(
        keyword in error_text
        for keyword in model_keywords
    )


# ============================================================
# GEMINI REQUEST FUNCTION
# ============================================================

def ask_llm(
    prompt: str,
    max_retries: int = 2
) -> str:
    """
    Send a prompt to Gemini and return the text response.
    """

    last_error = None

    print("\n" + "=" * 70)
    print("GEMINI AI REQUEST STARTED")
    print("=" * 70)

    print(
        f"Prompt size: {len(prompt):,} characters"
    )

    for model_name in MODELS:

        print("\n" + "-" * 70)
        print(f"TRYING MODEL: {model_name}")
        print("-" * 70)

        for attempt in range(
            1,
            max_retries + 1
        ):

            try:

                print(
                    f"Attempt {attempt}/{max_retries}"
                )

                request_start = time.time()

                response = client.models.generate_content(
                    model=model_name,
                    contents=prompt
                )

                request_time = (
                    time.time() - request_start
                )

                response_text = getattr(
                    response,
                    "text",
                    None
                )

                if not response_text:
                    raise ValueError(
                        "Gemini returned an empty response."
                    )

                print(
                    f"SUCCESS WITH MODEL: {model_name}"
                )

                print(
                    f"Response time: "
                    f"{request_time:.2f} seconds"
                )

                print("=" * 70)

                return response_text.strip()

            except Exception as error:

                last_error = error

                print("\nERROR WITH GEMINI REQUEST")
                print(
                    f"Model: {model_name}"
                )
                print(
                    f"Error Type: "
                    f"{type(error).__name__}"
                )
                print(
                    f"Error Message: {str(error)}"
                )

                # ============================================
                # MODEL ERROR
                # ============================================

                if is_model_error(error):

                    print(
                        "\nGemini model is unavailable."
                    )

                    break

                # ============================================
                # QUOTA ERROR
                # ============================================

                if is_quota_error(error):

                    print(
                        "\nGemini quota or rate limit reached."
                    )

                    break

                # ============================================
                # RETRY TEMPORARY ERRORS
                # ============================================

                if attempt < max_retries:

                    print(
                        "\nTemporary error detected."
                    )

                    print(
                        "Waiting 2 seconds before retry..."
                    )

                    time.sleep(2)

                else:

                    print(
                        "\nRetries exhausted."
                    )

        print(
            "\nTrying next available model..."
        )

    # ========================================================
    # ALL MODELS FAILED
    # ========================================================

    print("\n" + "=" * 70)
    print("ALL GEMINI MODELS FAILED")
    print("=" * 70)

    raise Exception(
        "Gemini AI request failed after trying "
        "all available models. "
        f"Last error: {str(last_error)}"
    )