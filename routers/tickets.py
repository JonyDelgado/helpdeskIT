from fastapi import APIRouter, Request, Form
from fastapi.templating import Jinja2Templates
from sqlmodel import Session, select
from database import engine
from models import Ticket

router = APIRouter()
templates = Jinja2Templates(directory="templates")

@router.get("/tickets/new")
def new_ticket(request: Request):
    return templates.TemplateResponse("new_ticket.html", {"request": request})

@router.post("/tickets/new")
def create_ticket(request: Request, title: str = Form(), description: str = Form()):
    with Session(engine) as session:
        new = Ticket(title=title, description=description)
        session.add(new)
        session.commit()
        session.refresh(new)

    return templates.TemplateResponse("home.html", {"request": request, "msg": "Ticket creado"})
