from fastapi import FastAPI
from app.config import settings
from app.api import auth_routes, invoice_routes, payment_routes, webhook_routes, payout_routes

app = FastAPI(
    title="MovrPay Payroll Manager Backend",
    description="Backend API for MovrPay with Korapay payout integration",
    version="1.0.0",
)

app.include_router(auth_routes.router, prefix="/auth", tags=["Auth"])
app.include_router(invoice_routes.router, prefix="/invoices", tags=["Invoices"])
app.include_router(payment_routes.router, prefix="/payments", tags=["Payments"])
app.include_router(payout_routes.router, prefix="/payouts", tags=["Payouts (Payroll)"])
app.include_router(webhook_routes.router, prefix="/webhooks", tags=["Webhooks"])

@app.get("/")
def read_root():
    return {"message": "Welcome to MovrPay API"}
