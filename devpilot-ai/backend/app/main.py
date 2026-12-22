from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from uuid import uuid4
from .schemas import AnalyzeRequest, AnalysisReport
from .scanner import scan_repository
from .agents import deterministic_plan, maybe_enhance

app = FastAPI(title="DevPilot AI", version="1.0.0", description="Read-only, repository-aware engineering planning assistant.")
app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:5173"], allow_methods=["*"], allow_headers=["*"])
REPORTS: dict[str, dict] = {}

@app.get("/health")
def health():
    return {"status":"ok", "service":"DevPilot AI"}

@app.post("/api/analyze", response_model=AnalysisReport)
async def analyze(request: AnalyzeRequest):
    try:
        repo_name, files = scan_repository(request.repo_url)
        if not files:
            raise ValueError("No supported source files found in this repository.")
        plan = deterministic_plan(request.issue, files)
        plan, mode = await maybe_enhance(request.issue, files, plan)
        report = {"analysis_id": str(uuid4()), "repository": repo_name, "issue": request.issue,
                  **plan, "critic_feedback": ["Check whether the proposed files cover all call sites and tests.",
                  "Confirm assumptions against the issue owner before making changes."],
                  "validation_status": "Plan generated; human review required.", "mode": mode}
        REPORTS[report["analysis_id"]] = report
        return report
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    except Exception:
        raise HTTPException(status_code=500, detail="Analysis failed unexpectedly. Check backend logs.")

@app.get("/api/report/{analysis_id}", response_model=AnalysisReport)
def get_report(analysis_id: str):
    report = REPORTS.get(analysis_id)
    if not report: raise HTTPException(status_code=404, detail="Report not found (reports are stored in memory).")
    return report
