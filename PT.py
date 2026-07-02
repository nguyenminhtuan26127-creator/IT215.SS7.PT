from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import logging

app = FastAPI()

logging.basicConfig(level=logging.ERROR)
logger = logging.getLogger("payment_api")

orders_list = [
    {"id": 1, "code": "SP001", "payment_status": "PAID", "method": "BANK_TRANSFER"},
    {"id": 2, "code": "SP002", "payment_status": "UNPAID", "method": "NONE"},
]


orders_dict = {order["id"]: order for order in orders_list}


class PaymentResponse(BaseModel):
    id: int
    code: str
    payment_status: str
    method: str


@app.get("/orders/{order_id}/payment", response_model=PaymentResponse)
def get_payment_history(order_id: int):
    try:
        # Tra cứu đơn hàng không tồn tại 
        order = orders_dict.get(order_id)

        if order is None:
            # Ngoại lệ chủ động (raise chủ động), trả đúng mã RESTful, dừng luồng xử lý ngay
            raise HTTPException(
                status_code=404,
                detail=f"Không tìm thấy đơn hàng với id = {order_id}"
            )

        # Giả lập một đoạn logic nghiệp vụ có thể gây lỗi bất ngờ
        payment_info = {
            "id": order["id"],
            "code": order["code"],
            "payment_status": order["payment_status"],
            "method": order["method"],
        }

        return payment_info

    except HTTPException:
        # Cho phép HTTPException (lỗi nghiệp vụ đã kiểm soát) đi tiếp ra ngoài bình thường, không để khối except Exception bên dưới "nuốt" mất nó
        raise

    except Exception as e:
        # Chặn đứng Stack Trace / Unhandled Exception (OWASP A05) 
        logger.error(f"Lỗi hệ thống khi xử lý order_id={order_id}: {str(e)}", exc_info=True)

        # Trả về cho client một thông báo thân thiện, KHÔNG lộ chi tiết kỹ thuật
        raise HTTPException(
            status_code=500,
            detail="Đã có lỗi xảy ra, vui lòng thử lại sau"
        )