from fastapi import FastAPI , HTTPException , Request 
from pydantic import BaseModel , Field 
import logging

app = FastAPI()

@app.middleware("http")
async def log_requests(request: Request, call_next):
    response = await call_next(request)
    logging.info(request.method + " " + request.url.path + " -> " + str(response.status_code))
    return response

class ticket(BaseModel):
    customer_name: str = Field(min_length=1)
    title: str = Field(min_length=1)
    description: str = Field(min_length=5)
    priority: str

class Status(BaseModel):
    status:str

tickets = [{
    "id": 1,
    "customer_name": "David",
    "title": "Internet problem",
    "description": "No internet connection",
    "priority": "HIGH",
    "status": "OPEN"}
]

@app.get("/tickets/summary")
def get_summary():
    result = {
  "total": len(tickets),
  "open": 0,
  "in_progress": 0,
  "closed": 0,}
    for t in tickets:
        if t["status"] == "OPEN":
            result["open"] += 1
        elif t["status"] == "IN_PROGRESS":
            result["in_progress"] += 1
        elif t["status"] == "CLOSED":
            result["closed"] += 1
    return result

@app.post("/tickets",status_code=201)
def create_ticket(ticket:ticket):
    if ticket.priority.upper() not in ["HIGH","LOW","MEDIUM"]:
        raise HTTPException(status_code=422,detail="invalid priority")
    new_id = max([i["id"] for i in tickets],default=0) + 1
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

@app.patch("/tickets/{ticket_id}/status",status_code=200)
def upadate_status(ticket_id : int,status:Status):
    status.status = status.status.upper()
    if status.status not in ["CLOSED","IN_PROGRESS"]:
        raise HTTPException(status_code=422,detail="invalid priority")
    
    found = find_by_id(ticket_id)
    
    if status.status == found[0]["status"]:
        raise HTTPException(status_code=409)
    
    if status.status == "CLOSED":
        found[0]["status"] = "CLOSED"

    if status.status == "IN_PROGRESS":
        if found[0]["status"] != "OPEN":
            raise HTTPException(status_code=409)
        found[0]["status"] = "IN_PROGRESS"
    return found[0]["status"]

@app.delete("/tickets/{ticket_id}",status_code=204)
def delete_ticket(ticket_id:int):
    found = find_by_id(ticket_id)
    for i , t in enumerate(tickets):
        if t["id"] == ticket_id:
            if t["status"] != "CLOSED":
                raise HTTPException(status_code=409,detail="cannot delete")
            tickets.pop(i)



    
    


