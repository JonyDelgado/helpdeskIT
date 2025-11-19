from fastapi import FastAPI, Form, Request, HTTPException
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
import sqlite3

app = FastAPI()
templates = Jinja2Templates(directory="templates")

# -------------------------------
# BASE DE DATOS
# -------------------------------
conn = sqlite3.connect("helpdesk.db", check_same_thread=False)
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS tickets (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    description TEXT NOT NULL,
    status TEXT DEFAULT 'open'
)
""")
conn.commit()


# -------------------------------
# HOME (FORMULARIO)
# -------------------------------
@app.get("/", response_class=HTMLResponse)
def root(request: Request):
    return templates.TemplateResponse("form.html", {"request": request})


# -------------------------------
# CREAR TICKET
# -------------------------------
@app.post("/create")
def create_ticket(title: str = Form(...), description: str = Form(...)):
    cursor.execute("INSERT INTO tickets (title, description) VALUES (?, ?)", (title, description))
    conn.commit()
    return {"status": "ticket created"}


# -------------------------------
# LISTA DE TICKETS (HTML)
# -------------------------------
@app.get("/tickets", response_class=HTMLResponse)
def list_tickets(request: Request):
    cursor.execute("SELECT * FROM tickets ORDER BY id DESC")
    data = cursor.fetchall()
    return templates.TemplateResponse("tickets.html", {"request": request, "tickets": data})


# -------------------------------
# API ROUTES (JSON)
# -------------------------------
@app.get("/api/tickets")
def get_tickets():
    cursor.execute("SELECT * FROM tickets ORDER BY id DESC")
    return {"tickets": cursor.fetchall()}

@app.get("/api/tickets/{ticket_id}")
def get_ticket(ticket_id: int):
    cursor.execute("SELECT * FROM tickets WHERE id = ?", (ticket_id,))
    ticket = cursor.fetchone()
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")
    return {"ticket": ticket}

@app.delete("/api/tickets/{ticket_id}")
def delete_ticket(ticket_id: int):
    cursor.execute("DELETE FROM tickets WHERE id = ?", (ticket_id,))
    conn.commit()
    return {"status": "deleted"}




