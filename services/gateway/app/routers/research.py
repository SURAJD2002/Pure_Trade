from fastapi import APIRouter

from app.models.schemas import ResearchQueryRequest, ResearchQueryResponse
from app.services.research_agent import research_agent_service

router = APIRouter(prefix="/api/v1/research", tags=["research"])


@router.post("/query", response_model=ResearchQueryResponse)
async def research_query(body: ResearchQueryRequest) -> ResearchQueryResponse:
    return await research_agent_service.research(body.query, body.session_id)
