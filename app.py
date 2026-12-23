from datetime import date
from typing import Literal, Annotated

from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field, StringConstraints

from src.predict import predict_one
from src.text import classify_ticket
from src.agent import run_agent
from src.memory import Memory

app = FastAPI(
    title="Swiggy Care Copilot",
    version="2.0"
)

sessions = {}

NonEmpty = Annotated[
    str,
    StringConstraints(
        strip_whitespace=True,
        min_length=1
    )
]


class OrderInput(BaseModel):
    order_id: str = Field(pattern=r"^ORD\d{6}$")
    customer_id: str = Field(pattern=r"^C\d{4}$")
    order_date: date
    order_hour: int = Field(ge=0, le=23)
    city: NonEmpty
    city_tier: Literal["Metro", "Tier-2"]
    cuisine_category: Literal[
        "North Indian", "South Indian",
        "Biryani", "Fast Food",
        "Desserts", "Chinese"
    ]
    membership_level: Literal["Basic", "Silver", "Gold"]
    payment_mode: Literal[
        "UPI", "Card", "Cash on Delivery", "Wallet"
    ]
    weather: Literal["Clear", "Rain"]
    items_count: int = Field(gt=0)
    order_value_inr: float = Field(gt=0)
    delivery_distance_km: float = Field(ge=0)
    promised_eta_min: int = Field(gt=0)
    actual_delivery_min: int = Field(ge=0)
    restaurant_rating: float = Field(ge=0, le=5)
    customer_age: float = Field(gt=0)
    customer_tenure_days: int = Field(ge=0)
    orders_last_90d: int = Field(ge=0)
    avg_order_value_inr: float = Field(ge=0)
    is_high_value_order: bool


class TicketInput(BaseModel):
    text: NonEmpty


class AskInput(BaseModel):
    message: NonEmpty
    session_id: NonEmpty


@app.get("/health")
def health():
    return {
        "status": "healthy",
        "model_version": "v2"
    }


@app.post("/predict-risk")
def predict_risk(order: OrderInput):
    try:
        return predict_one(
            order.model_dump(mode="json")
        )
    except (ValueError, KeyError, TypeError) as exc:
        raise HTTPException(
            status_code=422,
            detail=str(exc)
        )


@app.post("/triage")
def triage(ticket: TicketInput):
    category, confidence = classify_ticket(ticket.text)

    return {
        "category": category,
        "confidence": confidence
    }


@app.post("/ask")
def ask(request: AskInput):
    session = sessions.setdefault(
        request.session_id, Memory()
    )

    result = run_agent(
        request.message, session
    )

    if result.get("error"):
        return JSONResponse(
            status_code=400,
            content=result
        )

    return result
