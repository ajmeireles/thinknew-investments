"""HTTP presentation boundary; no private data access or database connection."""

from fastapi import FastAPI
from pydantic import BaseModel
from typing import Literal


class Health(BaseModel):
    status: Literal["ok"] = "ok"


class Capabilities(BaseModel):
    mode: Literal["foundation"] = "foundation"
    authenticated_data: Literal[False] = False
    private_data: Literal[False] = False


app = FastAPI(title="ThinkNew Investments API", version="0.1.0")


@app.get("/health", response_model=Health, operation_id="getHealth")
def health() -> Health:
    return Health()


@app.get("/v1/capabilities", response_model=Capabilities, operation_id="getCapabilities")
def capabilities() -> Capabilities:
    return Capabilities()
