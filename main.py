
from fastapi import FastAPI

from app.database import Base, engine
import app.models

from app.routes.auth_routes import router as auth_router
from app.routes.order_routes import router as order_router
from app.routes.rider_routes import router as rider_router
from app.routes.tracking_routes import router as tracking_router


# Create database tables
Base.metadata.create_all(bind=engine)


# Create FastAPI application
app = FastAPI(
    title="Tomato Live API",
    description="Food Order Dispatch and Live Tracking Backend",
    version="1.0.0"
)


# Register API routes
app.include_router(auth_router)
app.include_router(order_router)
app.include_router(rider_router)
app.include_router(tracking_router)


@app.get("/")
def home():
    return {
        "message": "Welcome to Tomato Live API",
        "status": "Running successfully"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "message": "Tomato Live backend is working"
    }
