import uuid

from fastapi import FastAPI,Request

from app.api import review_analysis
from app.api.product import router as product_router
from app.api.review import router as review_router
from app.database import Base, engine
from app.exceptions.business import BusinessException
from app.exceptions.handlers import business_exception_handler, global_exception_handler
app = FastAPI()

@app.middleware("http")
async def request_id_middleware(request: Request, call_next):
    request_id = request.headers.get("X-Request-Id")

    if not request_id:
        request_id = str(uuid.uuid4())

    request.state.request_id = request_id

    response = await call_next(request)
    response.headers["X-Request-Id"] = request_id

    return response

app.add_exception_handler(
    BusinessException,
    business_exception_handler
)

app.add_exception_handler(
    Exception,
    global_exception_handler
)

app.include_router(product_router)
app.include_router(review_router)
app.include_router(
    review_analysis.router,
    prefix="/api/v1"
)

Base.metadata.create_all(bind=engine)
