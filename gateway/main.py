"""API Gateway & Synthetic Demo Data Service for Money-Smart Banking Tutor."""

import os
import sys
from pathlib import Path

import httpx
from dotenv import load_dotenv
from fastapi import Depends, FastAPI, HTTPException, Request, Response
from fastapi.middleware.cors import CORSMiddleware

ROOT_DIR = Path(__file__).resolve().parents[1]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from shared.auth_deps import TokenUser, require_roles  # noqa: E402

load_dotenv(ROOT_DIR / ".env")

SERVICES = {
    "auth": os.getenv("AUTH_SERVICE_URL", "http://localhost:8001"),
    "m1": os.getenv("MODULE1_SERVICE_URL", "http://localhost:8002"),
    "m2": os.getenv("MODULE2_SERVICE_URL", "http://localhost:8003"),
    "m3": os.getenv("MODULE3_SERVICE_URL", "http://localhost:8004"),
    "m4": os.getenv("MODULE4_SERVICE_URL", "http://localhost:8005"),
}

app = FastAPI(
    title="Money-Smart API Gateway",
    description="Single public gateway routing to Auth and Modules 1-4.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

ALL_ROLES = require_roles(["learner", "trainer", "admin"])

SYNTHETIC_DEMO_STATEMENTS = [
    {
        "id": "demo_stmt_01",
        "title": "Sample Savings Account Statement (Synthetic - Asha Devi)",
        "bank_name": "Bharat Jan Vikas Bank (Demo)",
        "account_masked": "XXXX-XXXX-4821",
        "ifsc": "BJVB0000104",
        "period": "01-11-2026 to 30-11-2026",
        "opening_balance": "₹14,250.00",
        "closing_balance": "₹21,630.00",
        "transactions": [
            {"date": "02-11-2026", "description": "UPI/CR/Salary-Textiles", "type": "CREDIT", "amount": "₹12,000.00", "balance": "₹26,250.00"},
            {"date": "05-11-2026", "description": "UPI/DR/Kirana-Store", "type": "DEBIT", "amount": "₹850.00", "balance": "₹25,400.00"},
            {"date": "10-11-2026", "description": "NACH/DR/SHG-Loan-EMI", "type": "DEBIT", "amount": "₹2,500.00", "balance": "₹22,900.00"},
            {"date": "18-11-2026", "description": "ATM/WDL/Main-Market", "type": "DEBIT", "amount": "₹1,500.00", "balance": "₹21,400.00"},
            {"date": "28-11-2026", "description": "INT/CR/Quarterly-Interest", "type": "CREDIT", "amount": "₹230.00", "balance": "₹21,630.00"},
        ],
    }
]


@app.get("/health")
async def gateway_health():
    statuses = {}
    async with httpx.AsyncClient(timeout=2.5) as client:
        for name, base_url in SERVICES.items():
            try:
                r = await client.get(f"{base_url}/health")
                statuses[name] = r.json() if r.status_code == 200 else {"status": "unhealthy", "code": r.status_code}
            except Exception as exc:
                statuses[name] = {"status": "unreachable", "error": str(exc)}
    return {"status": "healthy", "service": "api_gateway", "downstream": statuses}


@app.get("/api/demo/statements")
async def get_synthetic_statements(user: TokenUser = Depends(ALL_ROLES)):
    return {"statements": SYNTHETIC_DEMO_STATEMENTS}


async def _proxy(request: Request, target_base: str, path: str) -> Response:
    url = f"{target_base}{path}"
    headers = {
        k: v
        for k, v in request.headers.items()
        if k.lower() not in {"host", "content-length"}
    }
    body = await request.body()
    async with httpx.AsyncClient(timeout=60.0) as client:
        try:
            resp = await client.request(
                method=request.method,
                url=url,
                params=request.query_params,
                headers=headers,
                content=body,
            )
        except httpx.RequestError as exc:
            raise HTTPException(
                status_code=502,
                detail=f"Downstream service unavailable ({target_base}): {exc}",
            )
    excluded = {"content-encoding", "transfer-encoding", "connection"}
    resp_headers = {k: v for k, v in resp.headers.items() if k.lower() not in excluded}
    return Response(content=resp.content, status_code=resp.status_code, headers=resp_headers)


@app.api_route("/auth/{path:path}", methods=["GET", "POST", "PUT", "DELETE"])
async def proxy_auth(request: Request, path: str):
    return await _proxy(request, SERVICES["auth"], f"/auth/{path}")


@app.api_route("/api/m1/{path:path}", methods=["GET", "POST"])
async def proxy_m1(request: Request, path: str):
    return await _proxy(request, SERVICES["m1"], f"/api/m1/{path}")


@app.api_route("/api/m2/{path:path}", methods=["GET", "POST"])
async def proxy_m2(request: Request, path: str):
    return await _proxy(request, SERVICES["m2"], f"/api/m2/{path}")


@app.api_route("/api/m3/{path:path}", methods=["GET", "POST"])
async def proxy_m3(request: Request, path: str):
    return await _proxy(request, SERVICES["m3"], f"/api/m3/{path}")


@app.api_route("/api/m4/{path:path}", methods=["GET", "POST"])
async def proxy_m4(request: Request, path: str):
    return await _proxy(request, SERVICES["m4"], f"/api/m4/{path}")
