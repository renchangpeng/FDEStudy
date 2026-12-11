from fastapi import FastAPI
from app.api.product import router as product_router
from app.api.review import router as review_router
from app.database import Base, engine
from app.exceptions.business import BusinessException
from app.exceptions.handlers import business_exception_handler, global_exception_handler
from app.config.settings import settings

print("当前环境：", settings.app_env)
print("是否生产环境：", settings.is_production)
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

Base.metadata.create_all(bind=engine)
