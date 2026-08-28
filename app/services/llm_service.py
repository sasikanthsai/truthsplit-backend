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

MODELS = [

    "gemini-2.5-flash",

    "gemini-2.5-flash-lite",

    "gemini-2.0-flash"
]


# ============================================================
# ERROR DETECTION
# ============================================================

def is_quota_error(error) -> bool:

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

    error_text = str(error).lower()

    model_keywords = [

        "404",

        "not found",

        "model not found",

        "unsupported model",

        "invalid model"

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

    last_error = None

    print("\n" + "=" * 70)
    print("GEMINI AI REQUEST STARTED")
    print("=" * 70)

    print(
        f"Prompt size: "
        f"{len(prompt):,} characters"
    )

    for model_name in MODELS:

        print("\n" + "-" * 70)
        print(
            f"TRYING MODEL: {model_name}"
        )
        print("-" * 70)

        for attempt in range(
            1,
            max_retries + 1
        ):

            try:

                print(
                    f"Attempt "
                    f"{attempt}/{max_retries}"
                )

                request_start = time.time()

                response = client.models.generate_content(

                    model=model_name,

                    contents=prompt

                )

                request_time = (
                    time.time()
                    - request_start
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
                    f"SUCCESS WITH MODEL: "
                    f"{model_name}"
                )

                print(
                    f"Response time: "
                    f"{request_time:.2f} seconds"
                )

                print("=" * 70)

                return response_text.strip()

            except Exception as error:

                last_error = error

                print(
                    f"\nERROR WITH MODEL: "
                    f"{model_name}"
                )

                print(
                    f"Error type: "
                    f"{type(error).__name__}"
                )

                print(
                    f"Error message: "
                    f"{str(error)}"
                )

                # ============================================
                # QUOTA / RATE LIMIT
                # ============================================

                if is_quota_error(error):

                    print(
                        "\nQuota or rate limit reached."
                    )

                    print(
                        "Moving immediately to "
                        "the next model."
                    )

                    break

                # ============================================
                # MODEL NOT AVAILABLE
                # ============================================

                if is_model_error(error):

                    print(
                        "\nThis model is not available."
                    )

                    print(
                        "Moving immediately to "
                        "the next model."
                    )

                    break

                # ============================================
                # TEMPORARY ERROR
                # ============================================

                if attempt < max_retries:

                    print(
                        "\nTemporary request failure."
                    )

                    print(
                        "Waiting 2 seconds before retry..."
                    )

                    time.sleep(2)

                else:

                    print(
                        "\nRetries exhausted for "
                        f"{model_name}."
                    )

        print(
            "\nTrying the next available model..."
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