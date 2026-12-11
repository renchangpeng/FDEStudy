from fastapi import Request
from fastapi.responses import JSONResponse

from app.exceptions.business import BusinessException
from app.utils.logger import logger

async def business_exception_handler(
        request: Request,
        exc: BusinessException
):
    return JSONResponse(
        status_code=exc.code,
        content={
            "code": exc.code,
            "message": exc.message,
            "data": None
        }
    )

async def global_exception_handler(
        request: Request,
        exc: Exception
):
    logger.exception("系统发生未处理异常")
    return JSONResponse(
        status_code=500,
        content={
            "code": 500,
            "message":"服务器内部错误",
            "data": None
        }
    )