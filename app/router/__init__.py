from app.router.health import router as health_router
from app.router.market_data import router as market_data_router
from app.router.research import router as research_router

routers = (health_router, market_data_router, research_router)

