from datetime import datetime

from app.agents.paper_agent import analyze_paper
from app.agents.contradiction_agent import detect_contradiction
from app.agents.investigation_agent import investigate_difference
from app.agents.reliability_agent import assess_reliability
from app.agents.synthesis_agent import create_final_synthesis


def get_timestamp():
    return datetime.now().isoformat()


def create_agent_status(
    agent_name: str
) -> dict:

    return {
        "agent": agent_name,
        "status": "pending",
        "started_at": None,
        "completed_at": None,
        "error": None
    }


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

    # ==========================================
    # AGENT 1A - PAPER A ANALYSIS
    # ==========================================

    try:

        workflow_status[
            "paper_a_analysis"
        ]["status"] = "running"

        workflow_status[
            "paper_a_analysis"
        ]["started_at"] = get_timestamp()

        print("\n[1/6] Analyzing Paper A...")

        results["paper_a_analysis"] = analyze_paper(
            paper_a_text
        )

        workflow_status[
            "paper_a_analysis"
        ]["status"] = "completed"

        workflow_status[
            "paper_a_analysis"
        ]["completed_at"] = get_timestamp()

    except Exception as error:

        workflow_status[
            "paper_a_analysis"
        ]["status"] = "failed"

        workflow_status[
            "paper_a_analysis"
        ]["error"] = str(error)

        raise


    # ==========================================
    # AGENT 1B - PAPER B ANALYSIS
    # ==========================================

    try:

        workflow_status[
            "paper_b_analysis"
        ]["status"] = "running"

        workflow_status[
            "paper_b_analysis"
        ]["started_at"] = get_timestamp()

        print("\n[2/6] Analyzing Paper B...")

        results["paper_b_analysis"] = analyze_paper(
            paper_b_text
        )

        workflow_status[
            "paper_b_analysis"
        ]["status"] = "completed"

        workflow_status[
            "paper_b_analysis"
        ]["completed_at"] = get_timestamp()

    except Exception as error:

        workflow_status[
            "paper_b_analysis"
        ]["status"] = "failed"

        workflow_status[
            "paper_b_analysis"
        ]["error"] = str(error)

        raise


    # ==========================================
    # AGENT 2 - CONTRADICTION DETECTION
    # ==========================================

    try:

        workflow_status[
            "contradiction_detection"
        ]["status"] = "running"

        workflow_status[
            "contradiction_detection"
        ]["started_at"] = get_timestamp()

        print("\n[3/6] Detecting contradictions...")

        results[
            "contradiction_analysis"
        ] = detect_contradiction(

            results["paper_a_analysis"],

            results["paper_b_analysis"]
        )

        workflow_status[
            "contradiction_detection"
        ]["status"] = "completed"

        workflow_status[
            "contradiction_detection"
        ]["completed_at"] = get_timestamp()

    except Exception as error:

        workflow_status[
            "contradiction_detection"
        ]["status"] = "failed"

        workflow_status[
            "contradiction_detection"
        ]["error"] = str(error)

        raise


    # ==========================================
    # AGENT 3 - INVESTIGATION
    # ==========================================

    try:

        workflow_status[
            "investigation"
        ]["status"] = "running"

        workflow_status[
            "investigation"
        ]["started_at"] = get_timestamp()

        print("\n[4/6] Investigating differences...")

        results[
            "investigation_analysis"
        ] = investigate_difference(

            results["paper_a_analysis"],

            results["paper_b_analysis"],

            results[
                "contradiction_analysis"
            ]
        )

        workflow_status[
            "investigation"
        ]["status"] = "completed"

        workflow_status[
            "investigation"
        ]["completed_at"] = get_timestamp()

    except Exception as error:

        workflow_status[
            "investigation"
        ]["status"] = "failed"

        workflow_status[
            "investigation"
        ]["error"] = str(error)

        raise


    # ==========================================
    # AGENT 4 - RELIABILITY
    # ==========================================

    try:

        workflow_status[
            "reliability"
        ]["status"] = "running"

        workflow_status[
            "reliability"
        ]["started_at"] = get_timestamp()

        print("\n[5/6] Assessing evidence reliability...")

        results[
            "reliability_analysis"
        ] = assess_reliability(

            results["paper_a_analysis"],

            results["paper_b_analysis"],

            results[
                "contradiction_analysis"
            ],

            results[
                "investigation_analysis"
            ]
        )

        workflow_status[
            "reliability"
        ]["status"] = "completed"

        workflow_status[
            "reliability"
        ]["completed_at"] = get_timestamp()

    except Exception as error:

        workflow_status[
            "reliability"
        ]["status"] = "failed"

        workflow_status[
            "reliability"
        ]["error"] = str(error)

        raise


    # ==========================================
    # AGENT 5 - FINAL SYNTHESIS
    # ==========================================

    try:

        workflow_status[
            "final_synthesis"
        ]["status"] = "running"

        workflow_status[
            "final_synthesis"
        ]["started_at"] = get_timestamp()

        print("\n[6/6] Creating final synthesis...")

        results[
            "final_synthesis"
        ] = create_final_synthesis(

            results["paper_a_analysis"],

            results["paper_b_analysis"],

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

        workflow_status[
            "final_synthesis"
        ]["status"] = "completed"

        workflow_status[
            "final_synthesis"
        ]["completed_at"] = get_timestamp()

    except Exception as error:

        workflow_status[
            "final_synthesis"
        ]["status"] = "failed"

        workflow_status[
            "final_synthesis"
        ]["error"] = str(error)

        raise


    print("\n" + "=" * 70)
    print("TRUTHSPLIT AGENT ORCHESTRATOR COMPLETED")
    print("=" * 70)

    return {

        "workflow_status": workflow_status,

        "results": results
    }