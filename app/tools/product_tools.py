
def get_product_info(product_id:int):
    """
    获取商品基本信息
    Args:
        product_id: 商品ID
    Returns:
        商品基本信息
    """

    # 暂时使用模拟数据
    products = {
        1: {
            "id": 1,
            "name": "无线蓝牙耳机",
            "price": 199,
            "description": "蓝牙5.3，续航5小时"
        },
        2: {
            "id": 2,
            "name": "智能保温杯",
            "price": 89,
            "description": "智能温度显示，容量500ml"
        }
    }

    return products.get(product_id)
