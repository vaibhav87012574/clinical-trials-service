from fastapi import FastAPI

from app.routes.trials import router


app = FastAPI(
    title="Clinical Trials Management Service",
    description="API for managing clinical trial information",
    version="1.0.0"
)


# Register API routes
app.include_router(router)


@app.get("/")
def home():

    return {
        "message": "Welcome to Clinical Trials Management Service"
    }


@app.get("/health")
def health_check():

    return {
        "status": "healthy",
        "message": "Clinical Trials API is running"
    }
