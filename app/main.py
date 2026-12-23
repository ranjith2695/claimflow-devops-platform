from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel, Field
from typing import Dict
from uuid import uuid4
from datetime import datetime, timezone

app = FastAPI(
    title="ClaimFlow API",
    description="Healthcare Claims Processing Platform",
    version="1.0.0"
)

# Temporary in-memory storage
claims: Dict[str, dict] = {}


class ClaimRequest(BaseModel):
    member_id: str = Field(..., min_length=3)
    provider_name: str = Field(..., min_length=2)
    claim_amount: float = Field(..., gt=0)
    description: str


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "service": "ClaimFlow API"
    }


@app.post("/claims", status_code=status.HTTP_201_CREATED)
def create_claim(claim: ClaimRequest):
    claim_id = str(uuid4())

    claim_record = {
        "claim_id": claim_id,
        "member_id": claim.member_id,
        "provider_name": claim.provider_name,
        "claim_amount": claim.claim_amount,
        "description": claim.description,
        "status": "SUBMITTED",
        "created_at": datetime.now(timezone.utc).isoformat()
    }

    claims[claim_id] = claim_record

    return {
        "message": "Claim submitted successfully",
        "claim": claim_record
    }


@app.get("/claims")
def get_all_claims():
    return {
        "total_claims": len(claims),
        "claims": list(claims.values())
    }


@app.get("/claims/{claim_id}")
def get_claim(claim_id: str):
    claim = claims.get(claim_id)

    if not claim:
        raise HTTPException(
            status_code=404,
            detail="Claim not found"
        )

    return claim
