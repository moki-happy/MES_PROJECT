from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse

from core.templates import templates

router = APIRouter(tags=["cat"])

# GET localhost:8080/image/classification
@router.get("/", response_class=HTMLResponse)
def show_cat(request: Request):
    return templates.TemplateResponse(
        "image_cat.html",
        {"request": request}
    )