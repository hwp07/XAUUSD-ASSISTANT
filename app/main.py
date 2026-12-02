from contextlib import asynccontextmanager
from fastapi import FastAPI
from app.db.session import Base, engine
from app.router import routers


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)  # Phase 1 bootstrap; migrations later
    yield


app = FastAPI(
    title="XAUUSD Continuous Research Assistant",
    version="1.0.0-phase1",
    lifespan=lifespan,
)

for router in routers:
    app.include_router(router)
