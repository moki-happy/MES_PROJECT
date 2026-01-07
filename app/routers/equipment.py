from fastapi import APIRouter, Request, Depends, Form, Body
from fastapi.responses import HTMLResponse, RedirectResponse
from sqlalchemy.orm import Session

from core.database import get_db
from core.templates import templates
from services import equipment as svc

router = APIRouter(tags=["equipment"])


# POST localhost:8000/equipment/sensor
@router.post("/sensor")
def create_equipment_sensor_data(request: Request, data: dict = Body, db: Session = Depends(get_db)):
    print(f"장비 ID    : {data['equipment_id']}")
    print(f"타임스탬프 : {data['timestamp']}")
    print(f"온도       : {data['temperature']}")
    print(f"진동       : {data['vibration']}")
    print(f"전류       : {data['current']}")
    print(f"RPM        : {data['rpm']}")
    print(f"압력       : {data['pressure']}")
    
    svc.create_equipment_sensor_data(request, db, data)
    return {"status": "sensor data received"}
