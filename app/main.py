import os
import uuid
import pymysql

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel, Field
from typing import Optional

load_dotenv()

app = FastAPI(
    title="ClaimFlow API",
    description="Healthcare Claims Processing Platform",
    version="2.0.0"
)


def get_db_connection():
    return pymysql.connect(
        host=os.getenv("DB_HOST"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        database=os.getenv("DB_NAME"),
        cursorclass=pymysql.cursors.DictCursor,
        autocommit=True
    )


class ClaimRequest(BaseModel):
    member_id: str = Field(..., min_length=3)
    provider_name: str = Field(..., min_length=2)
    claim_amount: float = Field(..., gt=0)
    description: str


@app.get("/health")
def health_check():
    try:
        connection = get_db_connection()
        connection.close()

        return {
            "status": "healthy",
            "database": "connected",
            "service": "ClaimFlow API"
        }

    except Exception as error:
        raise HTTPException(
            status_code=503,
            detail="Database connection failed"
        )


@app.post("/claims", status_code=status.HTTP_201_CREATED)
def create_claim(claim: ClaimRequest):
    claim_id = str(uuid.uuid4())

    try:
        connection = get_db_connection()

        with connection.cursor() as cursor:
            sql = """
                INSERT INTO claims
                (claim_id, member_id, provider_name,
                 claim_amount, description, status)
                VALUES (%s, %s, %s, %s, %s, %s)
            """

            cursor.execute(sql, (
                claim_id,
                claim.member_id,
                claim.provider_name,
                claim.claim_amount,
                claim.description,
                "SUBMITTED"
            ))

        connection.close()

        return {
            "message": "Claim submitted successfully",
            "claim_id": claim_id,
            "status": "SUBMITTED"
        }

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Unable to save claim"
        )


@app.get("/claims")
def get_all_claims():
    try:
        connection = get_db_connection()

        with connection.cursor() as cursor:
            cursor.execute("SELECT * FROM claims ORDER BY id DESC")
            records = cursor.fetchall()

        connection.close()

        return {
            "total_claims": len(records),
            "claims": records
        }

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Unable to retrieve claims"
        )


@app.get("/claims/{claim_id}")
def get_claim(claim_id: str):
    try:
        connection = get_db_connection()

        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT * FROM claims WHERE claim_id = %s",
                (claim_id,)
            )
            record = cursor.fetchone()

        connection.close()

        if not record:
            raise HTTPException(
                status_code=404,
                detail="Claim not found"
            )

        return record

    except HTTPException:
        raise

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Unable to retrieve claim"
        )
