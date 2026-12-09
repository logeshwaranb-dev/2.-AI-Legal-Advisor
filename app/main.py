from fastapi import FastAPI

from app.api.routes import router


app = FastAPI(
    title="AI Legal Advisor",
    description="AI-powered contract review and risk analysis using RAG.",
    version="1.0.0"
)

app.include_router(router)


# the API server is running.
@app.get("/")
def health_check():

    return {
        "message": "AI Legal Advisor API is running.",
        "status": "success"
    }
