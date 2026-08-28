from datetime import datetime

from app.agents.paper_agent import analyze_paper
from app.agents.contradiction_agent import detect_contradiction
from app.agents.investigation_agent import investigate_difference
from app.agents.reliability_agent import assess_reliability
from app.agents.synthesis_agent import create_final_synthesis


# ==================================================
# HELPER FUNCTIONS
# ==================================================

def get_timestamp():
    return datetime.now().isoformat()


def create_agent_status(agent_name: str) -> dict:
    return {
        "agent": agent_name,
        "status": "pending",
        "started_at": None,
        "completed_at": None,
        "error": None
    }


def mark_agent_running(
    workflow_status: dict,
    agent_key: str
):
    workflow_status[agent_key]["status"] = "running"
    workflow_status[agent_key]["started_at"] = get_timestamp()
    workflow_status[agent_key]["error"] = None


def mark_agent_completed(
    workflow_status: dict,
    agent_key: str
):
    workflow_status[agent_key]["status"] = "completed"
    workflow_status[agent_key]["completed_at"] = get_timestamp()


def mark_agent_failed(
    workflow_status: dict,
    agent_key: str,
    error
):
    workflow_status[agent_key]["status"] = "failed"
    workflow_status[agent_key]["completed_at"] = get_timestamp()
    workflow_status[agent_key]["error"] = str(error)


def validate_agent_result(
    result,
    agent_name: str
):
    """
    Ensure the agent returned valid data and did not
    silently return an error dictionary.
    """

    if result is None:
        raise RuntimeError(
            f"{agent_name} returned no result."
        )

    if not isinstance(result, dict):
        raise RuntimeError(
            f"{agent_name} returned an invalid result type: "
            f"{type(result).__name__}"
        )

    if result.get("error"):
        raise RuntimeError(
            f"{agent_name} failed: "
            f"{result.get('error')}"
        )

    return result


# ==================================================
# MAIN TRUTHSPLIT WORKFLOW
# ==================================================

def run_truthsplit_workflow(
    paper_a_text: str,
    paper_b_text: str
) -> dict:

    print("\n" + "=" * 70)
    print("TRUTHSPLIT AGENT ORCHESTRATOR STARTED")
    print("=" * 70)

    workflow_status = {

        "paper_a_analysis": create_agent_status(
            "Paper Analysis Agent - Paper A"
        ),

        "paper_b_analysis": create_agent_status(
            "Paper Analysis Agent - Paper B"
        ),

        "contradiction_detection": create_agent_status(
            "Contradiction Detection Agent"
        ),

        "investigation": create_agent_status(
            "Investigation Agent"
        ),

        "reliability": create_agent_status(
            "Evidence and Reliability Agent"
        ),

        "final_synthesis": create_agent_status(
            "Final Synthesis Agent"
        )
    }

    results = {}

    # ==================================================
    # AGENT 1A - PAPER A ANALYSIS
    # ==================================================

    try:

        print("\n" + "-" * 70)
        print("[1/6] ANALYZING PAPER A")
        print("-" * 70)

        mark_agent_running(
            workflow_status,
            "paper_a_analysis"
        )

        result = analyze_paper(
            paper_a_text
        )

        results[
            "paper_a_analysis"
        ] = validate_agent_result(
            result,
            "Paper Analysis Agent - Paper A"
        )

        mark_agent_completed(
            workflow_status,
            "paper_a_analysis"
        )

        print(
            "[1/6] Paper A analysis completed successfully."
        )

    except Exception as error:

        mark_agent_failed(
            workflow_status,
            "paper_a_analysis",
            error
        )

        print(
            f"\nPaper A Analysis FAILED: {error}"
        )

        raise RuntimeError(
            f"Paper A analysis failed: {error}"
        )


    # ==================================================
    # AGENT 1B - PAPER B ANALYSIS
    # ==================================================

    try:

        print("\n" + "-" * 70)
        print("[2/6] ANALYZING PAPER B")
        print("-" * 70)

        mark_agent_running(
            workflow_status,
            "paper_b_analysis"
        )

        result = analyze_paper(
            paper_b_text
        )

        results[
            "paper_b_analysis"
        ] = validate_agent_result(
            result,
            "Paper Analysis Agent - Paper B"
        )

        mark_agent_completed(
            workflow_status,
            "paper_b_analysis"
        )

        print(
            "[2/6] Paper B analysis completed successfully."
        )

    except Exception as error:

        mark_agent_failed(
            workflow_status,
            "paper_b_analysis",
            error
        )

        print(
            f"\nPaper B Analysis FAILED: {error}"
        )

        raise RuntimeError(
            f"Paper B analysis failed: {error}"
        )


    # ==================================================
    # AGENT 2 - CONTRADICTION DETECTION
    # ==================================================

    try:

        print("\n" + "-" * 70)
        print("[3/6] DETECTING CONTRADICTIONS")
        print("-" * 70)

        mark_agent_running(
            workflow_status,
            "contradiction_detection"
        )

        result = detect_contradiction(

            results[
                "paper_a_analysis"
            ],

            results[
                "paper_b_analysis"
            ]
        )

        results[
            "contradiction_analysis"
        ] = validate_agent_result(
            result,
            "Contradiction Detection Agent"
        )

        mark_agent_completed(
            workflow_status,
            "contradiction_detection"
        )

        print(
            "[3/6] Contradiction detection completed successfully."
        )

    except Exception as error:

        mark_agent_failed(
            workflow_status,
            "contradiction_detection",
            error
        )

        print(
            f"\nContradiction Detection FAILED: {error}"
        )

        raise RuntimeError(
            f"Contradiction detection failed: {error}"
        )


    # ==================================================
    # AGENT 3 - RESEARCH INVESTIGATION
    # ==================================================

    try:

        print("\n" + "-" * 70)
        print("[4/6] INVESTIGATING DIFFERENCES")
        print("-" * 70)

        mark_agent_running(
            workflow_status,
            "investigation"
        )

        result = investigate_difference(

            results[
                "paper_a_analysis"
            ],

            results[
                "paper_b_analysis"
            ],

            results[
                "contradiction_analysis"
            ]
        )

        results[
            "investigation_analysis"
        ] = validate_agent_result(
            result,
            "Investigation Agent"
        )

        mark_agent_completed(
            workflow_status,
            "investigation"
        )

        print(
            "[4/6] Investigation completed successfully."
        )

    except Exception as error:

        mark_agent_failed(
            workflow_status,
            "investigation",
            error
        )

        print(
            f"\nInvestigation FAILED: {error}"
        )

        raise RuntimeError(
            f"Investigation failed: {error}"
        )


    # ==================================================
    # AGENT 4 - EVIDENCE AND RELIABILITY
    # ==================================================

    try:

        print("\n" + "-" * 70)
        print("[5/6] ASSESSING EVIDENCE RELIABILITY")
        print("-" * 70)

        mark_agent_running(
            workflow_status,
            "reliability"
        )

        result = assess_reliability(

            results[
                "paper_a_analysis"
            ],

            results[
                "paper_b_analysis"
            ],

            results[
                "contradiction_analysis"
            ],

            results[
                "investigation_analysis"
            ]
        )

        results[
            "reliability_analysis"
        ] = validate_agent_result(
            result,
            "Evidence and Reliability Agent"
        )

        mark_agent_completed(
            workflow_status,
            "reliability"
        )

        print(
            "[5/6] Reliability assessment completed successfully."
        )

    except Exception as error:

        mark_agent_failed(
            workflow_status,
            "reliability",
            error
        )

        print(
            f"\nReliability Assessment FAILED: {error}"
        )

        raise RuntimeError(
            f"Reliability assessment failed: {error}"
        )


    # ==================================================
    # AGENT 5 - FINAL SYNTHESIS
    # ==================================================

    try:

        print("\n" + "-" * 70)
        print("[6/6] CREATING FINAL SYNTHESIS")
        print("-" * 70)

        mark_agent_running(
            workflow_status,
            "final_synthesis"
        )

        result = create_final_synthesis(

            results[
                "paper_a_analysis"
            ],

            results[
                "paper_b_analysis"
            ],

            results[
                "contradiction_analysis"
            ],

            results[
                "investigation_analysis"
            ],

            results[
                "reliability_analysis"
            ]
        )

        results[
            "final_synthesis"
        ] = validate_agent_result(
            result,
            "Final Synthesis Agent"
        )

        mark_agent_completed(
            workflow_status,
            "final_synthesis"
        )

        print(
            "[6/6] Final synthesis completed successfully."
        )

    except Exception as error:

        mark_agent_failed(
            workflow_status,
            "final_synthesis",
            error
        )

        print(
            f"\nFinal Synthesis FAILED: {error}"
        )

        raise RuntimeError(
            f"Final synthesis failed: {error}"
        )


    # ==================================================
    # WORKFLOW COMPLETED
    # ==================================================

    print("\n" + "=" * 70)
    print("TRUTHSPLIT AGENT ORCHESTRATOR COMPLETED SUCCESSFULLY")
    print("=" * 70)

    print(
        "\nCompleted agents:"
    )

    for agent_key, status in workflow_status.items():

        print(
            f"- {agent_key}: "
            f"{status['status']}"
        )

    return {

        "success": True,

        "workflow_status": {

            "success": True,

            "status": "completed",

            "agents": workflow_status
        },

        "results": results
    }