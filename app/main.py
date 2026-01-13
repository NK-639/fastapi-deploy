"""
FastAPI Shaker Control Application

도메인 기반 아키텍처로 구성된 Klipper/Moonraker 기반 Shaker 제어 애플리케이션입니다.
"""
from fastapi import FastAPI
from app.domains.users import router as users_router
from app.domains.printer import run_router
from app.domains.shaker import router as shaker_router
from app.domains.websocket import router as ws_router
from app.config import LogConfig, get_logger
from app.config.database import init_db, close_db
from app.middleware import LoggingMiddleware, setup_cors_middleware
from app.handlers import setup_exception_handlers
from app.common.schemas import create_success_response

# 모델 import (SQLAlchemy가 테이블을 생성하기 위해 필요)
from app.domains.users.models import User  # noqa: F401

# 로깅 설정 초기화
LogConfig.setup_logging()
logger = get_logger(__name__)

# ========================================
# FastAPI 애플리케이션 설정
# ========================================
app = FastAPI(
    title="Shaker Control API",
    description="Klipper/Moonraker 기반 Shaker 제어 시스템",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

# ========================================
# 예외 핸들러 설정
# ========================================
# 예외 핸들러 등록 (미들웨어보다 먼저 설정)
setup_exception_handlers(app)

# ========================================
# 미들웨어 설정
# ========================================
# CORS 미들웨어 설정 (프로덕션에서는 allow_development=False로 변경)
setup_cors_middleware(app, allow_development=True)

# 로깅 미들웨어 추가
app.add_middleware(LoggingMiddleware)

# ========================================
# 라우터 등록
# ========================================
# Users 도메인 (예제 CRUD)
app.include_router(users_router)

# Printer 도메인 (프린터 제어)
app.include_router(run_router)


# Shaker 도메인 (Shaker 제어)
app.include_router(shaker_router)

# WebSocket 도메인 (실시간 통신)
app.include_router(ws_router)


# ========================================
# 이벤트 핸들러
# ========================================
@app.on_event("startup")
async def startup_event():
    """애플리케이션 시작 시 실행"""
    logger.info("🚀 Shaker Control API 서버 시작")
    await init_db()
    logger.info("📖 API 문서: http://127.0.0.1:8000/docs")


@app.on_event("shutdown")
async def shutdown_event():
    """애플리케이션 종료 시 실행"""
    await close_db()
    logger.info("🛑 Shaker Control API 서버 종료")


# ========================================
# Health Check 엔드포인트
# ========================================
@app.get("/", tags=["Health"])
async def root():
    """
    API 상태 확인

    Returns:
        dict: API 상태 정보
    """
    return create_success_response(
        message="Shaker Control API is running",
        data={
            "status": "healthy",
            "version": "1.0.0",
            "docs": "/docs"
        }
    )


@app.get("/health", tags=["Health"])
async def health_check():
    """
    헬스 체크 엔드포인트

    Returns:
        dict: 서버 상태
    """
    return create_success_response(
        message="서버가 정상 작동 중입니다",
        data={"status": "ok"}
    )


# ===========================================
# 실행 방법
# ===========================================
# 1. 의존성 설치:
#    pip install -r requirements.txt
#
# 2. 개발 서버 실행:
#    uvicorn app.main:app --reload
#
# 3. API 문서 확인:
#    http://127.0.0.1:8000/docs
