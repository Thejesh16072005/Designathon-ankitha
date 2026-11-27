import time
import uuid
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from src.core.config import get_settings
from src.api.routes import router
from src.database.session import engine, Base
from src.services.demo_store import STORE
import src.models.domain

settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    STORE.reset()
    async with engine.begin() as connection:
        await connection.run_sync(Base.metadata.create_all)
    yield


app = FastAPI(title=settings.app_name, version="1.0.0", docs_url="/docs", redoc_url="/redoc", lifespan=lifespan)
app.add_middleware(CORSMiddleware, allow_origins=settings.cors_origin_list, allow_credentials=True, allow_methods=["*"], allow_headers=["*"])
app.include_router(router, prefix="/api/v1")


@app.exception_handler(HTTPException)
async def http_error_handler(request: Request, exc: HTTPException):
    return JSONResponse(status_code=exc.status_code, content={"success":False,"error":{"code":exc.status_code,"message":exc.detail,"path":str(request.url.path)},"correlation_id":request.headers.get("X-Correlation-ID")})


@app.middleware("http")
async def observability_middleware(request: Request, call_next):
    correlation_id = request.headers.get("X-Correlation-ID", str(uuid.uuid4()))
    started = time.time()
    response = await call_next(request)
    response.headers["X-Correlation-ID"] = correlation_id
    response.headers["X-Response-Time-Ms"] = str(int((time.time()-started)*1000))
    return response


@app.get("/health")
async def health():
    return {"status":"healthy","ready":True,"demo_mode":settings.demo_mode,"service":settings.app_name,"version":"1.0.0"}


@app.get("/health/live")
async def liveness():
    return {"status":"alive"}


@app.get("/health/ready")
async def readiness():
    try:
        async with engine.connect() as connection:
            await connection.execute(__import__('sqlalchemy').text("SELECT 1"))
        return {"status":"ready","database":"connected","cache":"configured"}
    except Exception:
        raise HTTPException(status_code=503, detail="Database readiness check failed")
