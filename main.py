from fastapi import FastAPI

from routers.prediction import (
    router as prediction_router
)

from routers.report import (
    router as report_router
)

from routers.batch_prediction import (
    router as batch_prediction_router
)

# ==========================================
# CREATE FASTAPI APP
# ==========================================

app = FastAPI(
    title="Frailty Forecasting API"
)

# ==========================================
# REGISTER ROUTERS
# ==========================================

app.include_router(
    prediction_router
)

app.include_router(
    batch_prediction_router
)

app.include_router(
    report_router
)

# ==========================================
# HOME
# ==========================================

@app.get("/")
def home():

    return {

        "message":
        "Frailty Forecasting API Running"

    }