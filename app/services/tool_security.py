import uuid
from datetime import datetime, timedelta

from app.schemas.tool_security import PendingOperation

pending_operations = {}

products = {
    1001: {
        "product_id": 1001,
        "name": "无线蓝牙耳机",
        "price": 199.00
    }
}

def create_pending_operation(
    user_id: int,
    tool_name: str,
    arguments: dict
) -> PendingOperation:
    now = datetime.now()
    pending_operation = PendingOperation(
        operation_id=str(uuid.uuid4()),
        user_id=user_id,
        tool_name=tool_name,
        arguments=arguments,
        status="pending_confirmation",
        created_at=now,
        expires_at=now+timedelta(minutes=10)
    )
    pending_operations[pending_operation.operation_id] = pending_operation
    return pending_operation

def confirm_operation(
    operation_id: str,
    user_id: int
) -> PendingOperation:

    pending_operation = pending_operations.get(operation_id)
    if pending_operation is None:
        raise ValueError("此操作不存在")
    if pending_operation.user_id != user_id:
        raise ValueError("权限拒绝")
    if pending_operation.status != "pending_confirmation":
        raise ValueError("此操作已完成，请勿重复操作")

    now = datetime.now()
    if pending_operation.expires_at is not None and pending_operation.expires_at < now:
        pending_operation.status = "expired"
        raise ValueError("此操作已超时")

    pending_operation.status = "confirmed"
    return pending_operation

def update_product_price(product_id: int, new_price: float) -> dict:
    product = products.get(product_id)
    if product is None:
        raise ValueError("商品不存在")
    if validate_product_price(new_price) is False:
        raise ValueError("商品价格格式错误")
    old_price = product["price"]
    product["price"] = new_price
    return {
        "product_id": product_id,
        "old_price": old_price,
        "new_price": new_price
    }

def execute_confirmed_operation(operation_id: str, user_id: int) -> dict:
    pending_operation = pending_operations.get(operation_id)
    if pending_operation is None:
        raise ValueError("操作记录不存在")

    if pending_operation.user_id != user_id:
        raise ValueError("权限拒绝")

    if pending_operation.status != "confirmed":

        if pending_operation.status == "executed":
            if pending_operation.result is None:
                raise ValueError("操作已执行，但执行结果不存在")
            return pending_operation.result

        raise ValueError("此操作状态异常，无法操作")

    try:

        pending_operation.status = "executing"

        if pending_operation.tool_name == "update_product_price":
            arguments = pending_operation.arguments
            result = update_product_price(
                product_id=arguments["product_id"],
                new_price=arguments["new_price"]
            )
            pending_operation.status = "executed"
            pending_operation.result = result
            pending_operation.error = None
        else:
            pending_operation.status = "failed"
            pending_operation.result = None
            pending_operation.error = "工具不存在"
            raise ValueError("工具不存在")

    except Exception as e:
        pending_operation.status = "failed"
        pending_operation.result = None
        pending_operation.error = str(e)
        raise

    return result




def validate_product_price(price: float) -> bool:
    if isinstance(price, bool) or not isinstance(price, (int, float)):
        return False

    if price <= 0:
        return False
    if price > 999999:
        return False

    if (price * 100).is_integer() is False:
        return False

    return True

if __name__ == "__main__":
    try:
        pending_operation_create_result = create_pending_operation(
            user_id=1001,
            tool_name="update_product_price",
            arguments={"product_id": 9999, "new_price": 299.00}
        )
        confirm_result = confirm_operation(
            operation_id=pending_operation_create_result.operation_id,
            user_id=1002
        )

        execute_result = execute_confirmed_operation(
            operation_id=pending_operation_create_result.operation_id,
            user_id=1002
        )
    except Exception as e:
        print(e)

    print(pending_operation_create_result)