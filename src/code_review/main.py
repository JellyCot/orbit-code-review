"""FastAPI entry point for orbit-code-review."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from .models import ReviewRequest, ReviewResponse
from .agent import CodeReviewAgent

app = FastAPI(title="orbit-code-review", version="0.1.0")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

agent = CodeReviewAgent()


@app.get("/health")
async def health():
    return {"status": "ok", "mock_mode": agent.client.mock_mode}


@app.post("/api/review")
async def review(request: ReviewRequest):
    report, markdown = await agent.review(request)
    return ReviewResponse(
        report=report,
        tokens_used=agent.client.total_tokens,
        model=agent.client.model,
    )


@app.post("/api/review/stream")
async def review_stream(request: ReviewRequest):
    return StreamingResponse(agent.review_stream(request), media_type="text/event-stream")


@app.get("/api/stats")
async def stats():
    return agent.client.get_usage_stats()
