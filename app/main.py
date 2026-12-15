from fastapi import FastAPI

from app.api import review_analysis
from app.api.product import router as product_router
from app.api.review import router as review_router
from app.database import Base, engine
from app.exceptions.business import BusinessException
from app.exceptions.handlers import business_exception_handler, global_exception_handler
app = FastAPI()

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
