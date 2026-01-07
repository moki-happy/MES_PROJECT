from fastapi import APIRouter, Request, Depends, Form
from fastapi.responses import HTMLResponse, RedirectResponse
from sqlalchemy.orm import Session

from core.database import get_db
from core.templates import templates
from services import work as svc
from services.ai_work_time_prediction import get_work_time_sklearn_service, get_work_time_tensorflow_service

router = APIRouter(tags=["work"])

# localhost:8000/work/order
# 전체 작업지시서 조회
@router.get("/orders", response_class=HTMLResponse)
def list_orders(request: Request, db: Session = Depends(get_db)): #request는 Request타입이라는 뜻으로 그냥 개발자가 알아보기 위해 쓴거다 
                                                                  #db: Session 이것도 db가 Session타입이라는 뜻 알아보기 위해 쓴거
		# services/work.py 의 list_orders 함수 호출
    data = svc.list_orders(db)

    # orders_list.html에 request, data 변수를 전달하여 최종 HTML 문서를 완성
    return templates.TemplateResponse(
        "orders_list.html",
        {"request": request, **data}
    )
    # - `**data` -> Python의 딕셔너리 언패킹(unpacking) 연산자

@router.post("/orders")
def create_order(
    request: Request,
    db: Session = Depends(get_db),
    product_id: str = Form(...), # ...은 값이 무조건 들어와야하는거다.
    planned_qty: str = Form(...),   # 서비스에서 int로 변환
    due_date: str = Form(...),      # 서비스에서 datetime으로 변환
):
    # AI 예측(sklearn 모델 사용)
    work_time_service = get_work_time_sklearn_service()
    
    # 공정별 첫 번째 설비 매핑
    operation_equipments = {
        1: 'STN-PREP-1',   # 부품준비
        2: 'STN-A',       # 조립
        3: 'STN-INS-1',   # 검사
        4: 'STN-PKG-1'    # 포장
    }
    
    for op_seq in range(1, 5):
        equipment_id = operation_equipments[op_seq]
        prediction = work_time_service.predict(
            product_id=product_id, # 제품 ID
            operation_seq=op_seq, # 공정 
            equipment_id=equipment_id, # 설비 ID
            planned_qty=int(planned_qty) # 수량
        )
        print(f"AI 예측 결과 (공정 {op_seq}, 설비 {equipment_id}):", prediction)
    
    svc.create_order(request, db, product_id, planned_qty, due_date)
    return RedirectResponse(url="/work/orders", status_code=303)

@router.post("/inspections")
def create_inspections(
    db: Session = Depends(get_db),
    order_id: str = Form(...),
    product_id: str = Form(...),
    inspection_qty: str = Form(...), 
    inspector: str = Form(None),
    inspection_date: str = Form(...), 
):
    svc.create_inspection(db, order_id=order_id, product_id=product_id, inspection_qty=inspection_qty, inspector=inspector,inspection_date=inspection_date)
    return RedirectResponse(url="/quality/inspections", status_code=303)

@router.get("/orders/{order_id}", response_class=HTMLResponse)
def order_detail(order_id: str, request: Request, db: Session = Depends(get_db)):
    data = svc.get_order_detail(db, order_id)
    if not data:
        return HTMLResponse("Order not found", status_code=404)
    # 템플릿에 request와 상세 데이터 전달
    return templates.TemplateResponse(
        "orders_detail.html", 
        {"request": request, **data}
    )

@router.post("/orders/{order_id}/update")
def order_update(order_id: str,
                 planned_qty: str = Form(...),
                 due_date: str = Form(...),
                 db: Session = Depends(get_db)):
    updated = svc.update_order(
                                db, 
                                order_id, 
                                planned_qty_raw=planned_qty, 
                                due_date_raw=due_date, 
                            )
    if not updated:
        return HTMLResponse("Order not found", status_code=404)
    return RedirectResponse(url=f"/work/orders/", status_code=303)

@router.post("/orders/{order_id}/delete")
def order_delete(order_id: str, db: Session = Depends(get_db)):
    deleted = svc.delete_order(db, order_id)
    if not deleted:
        return HTMLResponse("Order not found", status_code=404)
    return RedirectResponse(url="/work/orders", status_code=303)

@router.get("/results", response_class=HTMLResponse)
def list_results(request: Request, db: Session = Depends(get_db)):
    # services/work.py 의 list_results 함수 호출
    data = svc.list_results(db)
    # results_list.html에 request, data 변수를 전달하여 최종 HTML 문서를 완성
    return templates.TemplateResponse(
        "results_list.html",
        {"request": request, **data}
    )

@router.get("/progress", response_class=HTMLResponse)
def list_progress(request: Request, db: Session = Depends(get_db)):
		# services/work.py 의 list_progress 함수 호출
    data = svc.list_progress(db)
    # progress_list.html에 request, data 변수를 전달하여 최종 HTML 문서를 완성
    return templates.TemplateResponse(
        "progress_list.html",
        {"request": request, **data}
    )
    
@router.post("/progress")
def advance_progress(
    db: Session = Depends(get_db),
    order_id: str = Form(...),
    operation_seq: str = Form(...),
    equipment_id: str = Form(None)
):
    svc.advance_progress(db, order_id, operation_seq, equipment_id)
    return RedirectResponse(url="/work/progress", status_code=303)