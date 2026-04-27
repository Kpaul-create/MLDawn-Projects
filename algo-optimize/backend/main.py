from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from models import CodeSubmission, AnalysisResult
from ai_pipeline import analyze_code

app = FastAPI(title="AlgoOptimize API")

# Allow CORS for Next.js frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # Update with frontend Vercel URL in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def read_root():
    return {"message": "Welcome to AlgoOptimize API"}

@app.post("/analyze", response_model=AnalysisResult)
async def analyze_submission(submission: CodeSubmission):
    try:
        if not submission.code.strip():
            raise HTTPException(status_code=400, detail="Code cannot be empty.")

        result = await analyze_code(submission.code, submission.language)
        return result
    except HTTPException as he:
        raise he
    except Exception as e:
        # In a real app, log the actual error internally
        raise HTTPException(status_code=500, detail=f"Error analyzing code: {str(e)}")
