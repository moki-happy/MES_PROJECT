import models
from fastapi import FastAPI, Depends, HTTPException, Request
# Depends: 의존성 HTTPException: 예외처리
from sqlalchemy import text
from sqlalchemy.orm import Session
from core.database import get_db
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from core.templates import templates
from core.init_database import create_tables
from core.init_master_data import seed_master_data
from core.load_ai_resource import setup_global_ai_assets
from routers import work
from routers import dashboard
from routers import quality
from routers import equipment
from fastapi.staticfiles import StaticFiles
from routers import image
from routers import part
from routers import cat
from routers import ai_chat
from routers.ai_chat import router as ai_chat_router



app = FastAPI()
app.mount("/static", StaticFiles(directory="public"), name="static")

# 정적 파일 서빙(선택) — /static/style.css 등
app.mount("/static", StaticFiles(directory="static"), name="static")

@app.on_event("startup")
def startup_event():
    create_tables()
    seed_master_data()
    setup_global_ai_assets(app)
    #df_orders = generate_work_orders_csv(num_orders=500, output_dir="sample_data")
    #df_results = generate_work_results_csv(df_orders, output_dir="sample_data")
    print("데이터베이스 테이블 초기화 완료")
    
    print("AI 모델 로드 중 ...")
    
    from services.ai_production_qty_prediction import get_production_qty_sklearn_service, get_production_qty_tensorflow_service
    get_production_qty_sklearn_service()
    get_production_qty_tensorflow_service()
    
    from services.ai_work_time_prediction import get_work_time_sklearn_service, get_work_time_tensorflow_service
    get_work_time_sklearn_service()
    get_work_time_tensorflow_service()
    
    print("AI 모델 로드 완료")

@app.get("/", response_class=HTMLResponse) # response_class=HTMLResponse HTML을 반환해준다.
def root(request: Request):
		# 해당 요청(http://localhost:8000/)에 대해 JSON 형식의 응답을 반환
    return templates.TemplateResponse( # TemplateResponse 알아서 템플릿 만들어서 반환해주겠다
	    "main.html", # 템플릿 이름
	    {"request": request, "title":"메인", "message":"FastAPI with Jinja2!"} #"request": request 이거는 디폴트로 그냥 넣기 request는 사용자의 정보같은거다. # 템플릿에 들어갈 변수
    )         # Jinja2는 템플릿 엔진
    # { } 이부분안에 HTML 문서 넣으면됌
    
app.include_router(work.router, prefix="/work") #  요청 URL이 localhost:8080/work 이면 이 라우터를 사용해서 처리
app.include_router(dashboard.router, prefix="/dashboard")
app.include_router(quality.router, prefix="/quality")
app.include_router(equipment.router, prefix="/equipment")
app.include_router(image.router, prefix="/image")
app.include_router(part.router, prefix="/part")
app.include_router(cat.router, prefix="/cat")
app.include_router(ai_chat_router, prefix="/ai_chat")



@app.get("/health")
def health():
		# 해당 요청((http://localhost:8000/health/)에 대해 JSON 형식의 응답을 반환
    return {"status": "ok"}

# DB 헬스 체크 엔드포인트
@app.get("/db-health")
def db_health(db: Session = Depends(get_db)):
    try:
        db.execute(text("SELECT 1"))  # 연결 및 간단 쿼리
        return {"db": "ok"}
    except Exception:
        raise HTTPException(status_code=500, detail="database error")
    
