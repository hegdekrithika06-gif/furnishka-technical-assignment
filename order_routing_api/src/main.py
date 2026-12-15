
from typing import Literal

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, ConfigDict, Field, field_validator

from src.routing import RoutingEngine


app = FastAPI(
    title="Order Routing API",
    description="Assigns eligible drivers and trucks to delivery orders.",
    version="1.0.0",
)

engine = RoutingEngine()


class OrderRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    order_id: str = Field(min_length=1)
    customer: str | None = None

    pickup_lat: float = Field(ge=-90, le=90)
    pickup_lon: float = Field(ge=-180, le=180)
    drop_lat: float = Field(ge=-90, le=90)
    drop_lon: float = Field(ge=-180, le=180)

    weight_kg: float = Field(gt=0)
    volume_m3: float = Field(gt=0)

    temp_controlled: bool
    hazmat: bool
    priority: Literal["express", "standard"]

    @field_validator("order_id")
    @classmethod
    def clean_order_id(cls, value):
        value = value.strip()
        if not value:
            raise ValueError("order_id cannot be empty")
        return value

    @field_validator("priority")
    @classmethod
    def clean_priority(cls, value):
        return value.strip().lower()


@app.get("/health")
def health():
    return {"status": "healthy"}


@app.get("/drivers")
def list_drivers(available_only: bool = False):
    return engine.get_drivers(available_only=available_only)


@app.get("/trucks")
def list_trucks(available_only: bool = False):
    return engine.get_trucks(available_only=available_only)


@app.post("/orders/route")
def route_order(order: OrderRequest):
    return engine.route_order(order.model_dump())


@app.post("/orders/route-batch")
def route_batch(orders: list[OrderRequest]):
    return engine.route_batch(
        [order.model_dump() for order in orders]
    )


@app.get("/assignments")
def list_assignments():
    return engine.get_assignments()


@app.get("/assignments/{order_id}")
def get_assignment(order_id: str):
    assignment = engine.get_assignment(order_id)

    if assignment is None:
        raise HTTPException(
            status_code=404,
            detail=f"No assignment found for order {order_id}",
        )

    return assignment


@app.delete("/assignments/{order_id}")
def cancel_assignment(order_id: str):
    assignment = engine.cancel_assignment(order_id)

    if assignment is None:
        raise HTTPException(
            status_code=404,
            detail="Active assignment not found",
        )

    return {
        "message": "Assignment cancelled successfully",
        "assignment": assignment,
    }


@app.post("/assignments/{order_id}/complete")
def complete_assignment(order_id: str):
    assignment = engine.complete_assignment(order_id)

    if assignment is None:
        raise HTTPException(
            status_code=404,
            detail="Active assignment not found",
        )

    return {
        "message": "Order marked as delivered",
        "assignment": assignment,
    }
