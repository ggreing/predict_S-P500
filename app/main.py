from fastapi import FastAPI
from app.api.v1.endpoints import stocks, news, reports

app = FastAPI(
    title="Stock Prediction API",
    description="An API for predicting stock prices using various methods.",
    version="1.0.0"
)

# Include the routers
app.include_router(stocks.router, prefix="/api/v1/stocks", tags=["stocks"])
app.include_router(news.router, prefix="/api/v1/news", tags=["news"])
app.include_router(reports.router, prefix="/api/v1/reports", tags=["reports"])


@app.get("/")
def read_root():
    return {"message": "Welcome to the Stock Prediction API"}
