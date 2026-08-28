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
        "Add it to your .env file."
    )


# ============================================================
# CREATE GEMINI CLIENT
# ============================================================

client = genai.Client(
    api_key=GEMINI_API_KEY
)


# ============================================================
# AVAILABLE MODELS
# ============================================================

# Try the preferred model first.
# If it hits quota, immediately move to the fallback.

MODELS = [
    "gemini-3.6-flash",
    "gemini-3.5-flash-lite",
]


# ============================================================
# HELPER FUNCTION
# ============================================================

def is_quota_error(error) -> bool:
    """
    Check whether the Gemini error is a quota
    or rate-limit error.
    """

    error_text = str(error).lower()

    quota_keywords = [
        "429",
        "resource_exhausted",
        "quota exceeded",
        "rate limit",
        "too many requests",
    ]

    return any(
        keyword in error_text
        for keyword in quota_keywords
    )


# ============================================================
# GEMINI REQUEST FUNCTION
# ============================================================

def ask_llm(
    prompt: str,
    max_retries: int = 2
) -> str:
    """
    Send a prompt to Gemini.

    Strategy:
    1. Try the preferred model.
    2. If quota/rate limit occurs, immediately
       switch to the next model.
    3. For other temporary errors, retry.
    """

    last_error = None

    print("\n" + "=" * 60)
    print("SENDING REQUEST TO GEMINI")
    print("=" * 60)

    print(
        f"Prompt size: {len(prompt):,} characters"
    )

    for model_name in MODELS:

        print("\n" + "-" * 60)
        print(f"Trying model: {model_name}")
        print("-" * 60)

        for attempt in range(
            1,
            max_retries + 1
        ):

            try:

                if attempt > 1:
                    print(
                        f"Retry attempt "
                        f"{attempt}/{max_retries}"
                    )

                # Send request to Gemini
                response = client.models.generate_content(
                    model=model_name,
                    contents=prompt
                )

                # Get response text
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
                    f"Success with model: "
                    f"{model_name}"
                )

                return response_text.strip()

            except Exception as error:

                last_error = error

                print(
                    f"Error with {model_name}:"
                )

                print(error)

                # ============================================
                # QUOTA ERROR
                # ============================================

                if is_quota_error(error):

                    print(
                        "\nQuota or rate limit reached "
                        f"for {model_name}."
                    )

                    print(
                        "Skipping immediately to the "
                        "next available model..."
                    )

                    # Do NOT wait 55 seconds.
                    # Immediately try the next model.
                    break

                # ============================================
                # OTHER ERRORS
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
                        "\nRetries exhausted for "
                        f"{model_name}."
                    )

        # Move to next model
        print(
            f"\nTrying next fallback model..."
        )

    # ========================================================
    # ALL MODELS FAILED
    # ========================================================

    raise Exception(
        "Gemini AI request failed after trying "
        "all available models. "
        f"Last error: {last_error}"
    )