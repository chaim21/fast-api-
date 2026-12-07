from fastapi import FastAPI , HTTPException
from pydantic import BaseModel , Field

app = FastAPI()

class ticket(BaseModel):
    costomer_name: str = Field(min_length=1)
    title: str = Field(min_length=1)
    description: str = Field(min_length=5)
    priority: str

tickets = [{
    "id": 1,
    "customer_name": "David",
    "title": "Internet problem",
    "description": "No internet connection",
    "priority": "HIGH",
    "status": "OPEN"}
]

@app.post("/tickets",status_code=201)
def create_ticket(ticket:ticket):
    if ticket.priority.upper() not in ["HIGH","LOW","MEDIUM"]:
        raise HTTPException(status_code=422,detail="invalid name or title")
    new_id = max([i["id"] for i in tickets]) + 1
    t1 = {"id": new_id,**ticket.model_dump(), "status":"OPEN"}
    tickets.append(t1)
    return "created"

@app.get("/tickets")
def get_ticket(priority:str | None = None ,status:str | None = None):
    found = search_ticket(priority,status)
    return found

def search_ticket(priority,status):
    if priority and status:
        found = [t for t in tickets if t["priority"] == priority and t["status"] == status]
        return found
    if priority:
        found = [t for t in tickets if t["priority"] == priority]
        return found
    if status:
        found = [t for t in tickets if t["status"] == status]
        return found
    return tickets

@app.get("/tickets/{ticket_id}")
def get_by_id(ticket_id:int):
    return find_by_id(ticket_id)

def find_by_id(id):
    found = [t for t in tickets if t["id"] == id]
    if found:
        return found
    raise HTTPException(status_code=404,detail="Ticket not found")


