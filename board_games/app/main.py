from fastapi import FastAPI, Request, HTTPException
from fastapi.staticfiles import StaticFiles
from starlette.responses import RedirectResponse

from app.routes.auth import router as auth_router
from app.routes.games import router as games_router
from app.routes.etl import router as etl_router
from app.routes.api import router as api_router
from app.seed import init_db
from app.templates import templates

app = FastAPI()

app.mount("/static", StaticFiles(directory="static"), name="static")

init_db()
app.include_router(auth_router)
app.include_router(games_router)
app.include_router(etl_router)
app.include_router(api_router)


@app.exception_handler(401)
def not_logged_in(request: Request, exc: HTTPException):
    response = RedirectResponse("/login", status_code=302)
    response.delete_cookie("session_id")
    return response


@app.exception_handler(403)
def forbidden(request: Request, exc: HTTPException):
    needed_role = exc.detail.get("needed_role") if isinstance(exc.detail, dict) else None
    return templates.TemplateResponse(
        request=request,
        name="403.html",
        context={"needed_role": needed_role},
        status_code=403,
    )
