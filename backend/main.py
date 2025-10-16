# main.py
from fastapi import FastAPI
from routes import autoModeRoute, manualModeRoute, selectMatchesRoute, homePageRoute, dataDashboardRoute

app = FastAPI()

app.title = "Squadify API"
app.include_router(homePageRoute.home_router, prefix="")

# Cricket related routes
app.include_router(selectMatchesRoute.selectMatches_router, prefix="/ipl/matches")
app.include_router(manualModeRoute.manualMode_router, prefix="/ipl/manual")
app.include_router(autoModeRoute.autoMode_router, prefix="/ipl/auto")

# Power BI routes
app.include_router(dataDashboardRoute.dataDashboard_router, prefix="/ipl/dashboard")
