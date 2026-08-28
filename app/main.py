from fastapi import FastAPI, UploadFile, File, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.services.pdf_service import extract_text_from_pdf
from app.agents.paper_agent import analyze_paper
from app.services.agent_orchestrator import run_truthsplit_workflow


# ==================================================
# CREATE FASTAPI APPLICATION
# ==================================================

app = FastAPI(
    title="TruthSplit API",
    description=(
        "An Agentic AI system for analyzing, comparing, "
        "investigating and synthesizing research papers."
    ),
    version="1.0.0"
)


# ==================================================
# CORS CONFIGURATION
# ==================================================

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ==================================================
# GLOBAL EXCEPTION HANDLER
# ==================================================

@app.exception_handler(Exception)
async def global_exception_handler(
    request: Request,
    exc: Exception
):

    print("\n" + "=" * 70)
    print("GLOBAL APPLICATION ERROR")
    print("=" * 70)

    print(f"Request URL: {request.url}")
    print(f"Error Type: {type(exc).__name__}")
    print(f"Error: {str(exc)}")

    print("=" * 70)

    return JSONResponse(
        status_code=500,
        content={
            "success": False,
            "error": str(exc),
            "message": "TruthSplit encountered an unexpected internal error."
        }
    )


# ==================================================
# HOME ENDPOINT
# ==================================================

@app.get("/")
def home():

    return {
        "success": True,
        "message": "TruthSplit Backend is Running",
        "system": "Multi-Agent Research Analysis System",
        "agents": [
            "Paper Analysis Agent",
            "Contradiction Detection Agent",
            "Investigation Agent",
            "Evidence and Reliability Agent",
            "Final Synthesis Agent"
        ]
    }


# ==================================================
# HEALTH CHECK
# ==================================================

@app.get("/health")
def health():

    return {
        "success": True,
        "status": "healthy",
        "service": "TruthSplit API",
        "version": "1.0.0"
    }


# ==================================================
# SINGLE PAPER ANALYSIS
# ==================================================

@app.post("/analyze-paper")
async def analyze_uploaded_paper(
    paper: UploadFile = File(...)
):

    try:

        # Validate filename
        if not paper.filename:

            raise HTTPException(
                status_code=400,
                detail="No filename received."
            )

        # Validate PDF
        if not paper.filename.lower().endswith(".pdf"):

            raise HTTPException(
                status_code=400,
                detail="Please upload a PDF file."
            )

        print("\n" + "=" * 70)
        print("TRUTHSPLIT SINGLE PAPER ANALYSIS")
        print("=" * 70)

        print(f"Paper: {paper.filename}")

        # Read uploaded file
        paper_content = await paper.read()

        if not paper_content:

            raise HTTPException(
                status_code=400,
                detail="The uploaded PDF is empty."
            )

        print(
            f"File size: {len(paper_content):,} bytes"
        )

        # Extract PDF text
        print("\nExtracting PDF text...")

        extracted_text = extract_text_from_pdf(
            paper_content
        )

        if not extracted_text:

            raise HTTPException(
                status_code=400,
                detail=(
                    "Could not extract text from this PDF. "
                    "The PDF may be scanned or image-based."
                )
            )

        extracted_text = extracted_text.strip()

        if len(extracted_text) < 100:

            raise HTTPException(
                status_code=400,
                detail=(
                    "The PDF contains too little extractable text."
                )
            )

        print(
            f"Extracted text: {len(extracted_text):,} characters"
        )

        # Run Paper Analysis Agent
        print("\nStarting Paper Analysis Agent...")

        analysis = analyze_paper(
            extracted_text
        )

        # Check agent error
        if isinstance(analysis, dict) and analysis.get("error"):

            raise HTTPException(
                status_code=500,
                detail=analysis["error"]
            )

        print(
            "\nSingle paper analysis completed successfully."
        )

        return {
            "success": True,
            "filename": paper.filename,
            "analysis": analysis
        }

    except HTTPException:
        raise

    except Exception as error:

        print(
            f"\nSingle Paper Analysis Error: {error}"
        )

        raise HTTPException(
            status_code=500,
            detail=str(error)
        )


# ==================================================
# COMPARE TWO RESEARCH PAPERS
# ==================================================

@app.post("/compare-papers")
async def compare_papers(

    paper_a: UploadFile = File(...),

    paper_b: UploadFile = File(...)
):

    try:

        # ==========================================
        # VALIDATE PAPER A
        # ==========================================

        if not paper_a.filename:

            raise HTTPException(
                status_code=400,
                detail="Paper A filename is missing."
            )

        if not paper_a.filename.lower().endswith(".pdf"):

            raise HTTPException(
                status_code=400,
                detail="Paper A must be a PDF file."
            )

        # ==========================================
        # VALIDATE PAPER B
        # ==========================================

        if not paper_b.filename:

            raise HTTPException(
                status_code=400,
                detail="Paper B filename is missing."
            )

        if not paper_b.filename.lower().endswith(".pdf"):

            raise HTTPException(
                status_code=400,
                detail="Paper B must be a PDF file."
            )

        print("\n" + "=" * 70)
        print("TRUTHSPLIT COMPARE PAPERS REQUEST")
        print("=" * 70)

        print(f"\nPaper A: {paper_a.filename}")
        print(f"Paper B: {paper_b.filename}")

        # ==========================================
        # READ PAPER A
        # ==========================================

        paper_a_content = await paper_a.read()

        if not paper_a_content:

            raise HTTPException(
                status_code=400,
                detail="Paper A is empty."
            )

        print(
            f"\nPaper A size: {len(paper_a_content):,} bytes"
        )

        # ==========================================
        # READ PAPER B
        # ==========================================

        paper_b_content = await paper_b.read()

        if not paper_b_content:

            raise HTTPException(
                status_code=400,
                detail="Paper B is empty."
            )

        print(
            f"Paper B size: {len(paper_b_content):,} bytes"
        )

        # ==========================================
        # EXTRACT PAPER A TEXT
        # ==========================================

        print("\n" + "-" * 70)
        print("EXTRACTING TEXT FROM PAPER A")
        print("-" * 70)

        paper_a_text = extract_text_from_pdf(
            paper_a_content
        )

        if not paper_a_text:

            raise HTTPException(
                status_code=400,
                detail="Could not extract text from Paper A."
            )

        paper_a_text = paper_a_text.strip()

        if len(paper_a_text) < 100:

            raise HTTPException(
                status_code=400,
                detail=(
                    "Paper A contains too little extractable text."
                )
            )

        print(
            f"Paper A extracted text: "
            f"{len(paper_a_text):,} characters"
        )

        # ==========================================
        # EXTRACT PAPER B TEXT
        # ==========================================

        print("\n" + "-" * 70)
        print("EXTRACTING TEXT FROM PAPER B")
        print("-" * 70)

        paper_b_text = extract_text_from_pdf(
            paper_b_content
        )

        if not paper_b_text:

            raise HTTPException(
                status_code=400,
                detail="Could not extract text from Paper B."
            )

        paper_b_text = paper_b_text.strip()

        if len(paper_b_text) < 100:

            raise HTTPException(
                status_code=400,
                detail=(
                    "Paper B contains too little extractable text."
                )
            )

        print(
            f"Paper B extracted text: "
            f"{len(paper_b_text):,} characters"
        )

        # ==========================================
        # START AGENT ORCHESTRATOR
        # ==========================================

        print("\n" + "=" * 70)
        print("STARTING TRUTHSPLIT AGENT ORCHESTRATOR")
        print("=" * 70)

        workflow_result = run_truthsplit_workflow(
            paper_a_text,
            paper_b_text
        )

        # ==========================================
        # VALIDATE WORKFLOW RESULT
        # ==========================================

        if not isinstance(workflow_result, dict):

            raise ValueError(
                "Agent orchestrator returned an invalid result."
            )

        print("\nWorkflow result received successfully.")

        print(
            f"Top-level workflow keys: "
            f"{list(workflow_result.keys())}"
        )

        # ==========================================
        # GET WORKFLOW STATUS
        # ==========================================

        workflow_status = workflow_result.get(
            "workflow_status",
            {}
        )

        print(
            f"Workflow status: {workflow_status}"
        )

        # ==========================================
        # CHECK WORKFLOW SUCCESS
        # ==========================================

        # The orchestrator returns:
        # {
        #     "workflow_status": {...},
        #     "results": {...}
        # }

        workflow_success = True

        # If workflow_status explicitly contains success=False,
        # treat the workflow as failed.
        if isinstance(workflow_status, dict):

            if workflow_status.get("success") is False:

                workflow_success = False

            if workflow_status.get("status") == "failed":

                workflow_success = False

        # If there is an explicit top-level success field,
        # respect it.
        if "success" in workflow_result:

            workflow_success = workflow_result.get("success")

        if not workflow_success:

            error_message = workflow_status.get(
                "error",
                workflow_result.get(
                    "error",
                    "TruthSplit workflow failed."
                )
            )

            return JSONResponse(
                status_code=500,
                content={
                    "success": False,
                    "error": error_message,
                    "workflow_status": workflow_status,
                    "partial_results": workflow_result.get(
                        "results",
                        {}
                    )
                }
            )

        # ==========================================
        # GET WORKFLOW RESULTS
        # ==========================================

        results = workflow_result.get(
            "results",
            {}
        )

        if not isinstance(results, dict):

            raise ValueError(
                "Workflow results are not in dictionary format."
            )

        print(
            f"Result keys: {list(results.keys())}"
        )

        # ==========================================
        # REQUIRED RESULT VALIDATION
        # ==========================================

        required_keys = [
            "paper_a_analysis",
            "paper_b_analysis",
            "contradiction_analysis",
            "investigation_analysis",
            "reliability_analysis",
            "final_synthesis"
        ]

        missing_keys = [

            key for key in required_keys

            if key not in results

        ]

        if missing_keys:

            raise ValueError(
                "Workflow completed but some expected "
                f"results are missing: {missing_keys}. "
                f"Available results: {list(results.keys())}"
            )

        print("\n" + "=" * 70)
        print("TRUTHSPLIT WORKFLOW COMPLETED SUCCESSFULLY")
        print("=" * 70)

        # ==========================================
        # BUILD FINAL RESPONSE
        # ==========================================

        final_response = {

            "success": True,

            "workflow_status": workflow_status,

            "paper_a": {
                "filename": paper_a.filename,
                "analysis": results.get(
                    "paper_a_analysis"
                )
            },

            "paper_b": {
                "filename": paper_b.filename,
                "analysis": results.get(
                    "paper_b_analysis"
                )
            },

            "contradiction_analysis": results.get(
                "contradiction_analysis"
            ),

            "investigation_analysis": results.get(
                "investigation_analysis"
            ),

            "reliability_analysis": results.get(
                "reliability_analysis"
            ),

            "final_synthesis": results.get(
                "final_synthesis"
            )
        }

        print("\nFinal API response built successfully.")

        return final_response

    except HTTPException:
        raise

    except Exception as error:

        print("\n" + "=" * 70)
        print("COMPARE PAPERS ERROR")
        print("=" * 70)

        print(f"Error Type: {type(error).__name__}")
        print(f"Error: {error}")

        raise HTTPException(
            status_code=500,
            detail=str(error)
        )