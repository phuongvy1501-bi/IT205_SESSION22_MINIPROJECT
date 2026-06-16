import logging

logging.basicConfig(
    level=logging.DEBUG,
    format="%(asctime)s - %(levelname)s - %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S"
)

logger = logging.getLogger(__name__)

PRICE_PER_KWH = 3000
DISCOUNT_THRESHOLD = 50000
DISCOUNT_RATE = 0.03


def find_device_by_id(devices_list, device_id):
    """Tìm thiết bị theo mã."""

    for device in devices_list:
        if device["id"] == device_id:
            return device

    return None


def show_devices(devices_list):
    """Hiển thị danh sách thiết bị."""

    logger.debug("Hiển thị danh sách thiết bị")

    if not devices_list:
        print("Hệ thống hiện chưa có thiết bị giám sát nào!")
        return

    print("-" * 95)
    print(
        f"{'MÃ THIẾT BỊ':<15}"
        f"{'VỊ TRÍ PHÂN XƯỞNG':<30}"
        f"{'CHỈ SỐ CŨ':>15}"
        f"{'CHỈ SỐ MỚI':>15}"
        f"{'TRẠNG THÁI':>20}"
    )
    print("-" * 95)

    for device in devices_list:
        print(
            f"{device['id']:<15}"
            f"{device['location']:<30}"
            f"{device['old_index']:>15,.2f}"
            f"{device['new_index']:>15,.2f}"
            f"{device['status']:>20}"
        )


def get_valid_index(message):
    """Nhập chỉ số hợp lệ."""

    while True:
        try:
            value = float(input(message))

            if value < 0:
                raise ValueError

            return value

        except ValueError:
            logger.error(
                "[Lỗi]: Kỹ thuật viên nhập sai định dạng số"
            )
            print(
                "[Lỗi] (ERR-E03): Định dạng không hợp lệ! "
                "Chỉ số điện phải là số lớn hơn hoặc bằng 0!"
            )


def update_indices(devices_list):
    """Cập nhật chỉ số điện."""

    logger.debug("Bắt đầu cập nhật chỉ số điện")

    if not devices_list:
        print("Danh sách thiết bị rỗng!")
        return

    device_id = input(
        "Nhập mã thiết bị cần cập nhật chỉ số: "
    ).strip()

    device = find_device_by_id(
        devices_list,
        device_id
    )

    if device is None:
        print(
            "[Lỗi] (ERR-E01): "
            "Mã thiết bị này không tồn tại trong danh sách hệ thống!"
        )
        return

    old_index = get_valid_index(
        "Nhập chỉ số cũ: "
    )

    while True:
        new_index = get_valid_index(
            "Nhập chỉ số mới: "
        )

        if new_index < old_index:
            print(
                "[Lỗi] (ERR-E02): "
                "Số liệu lỗi! Chỉ số mới không được nhỏ hơn chỉ số cũ!"
            )
            continue

        break

    device["old_index"] = old_index
    device["new_index"] = new_index

    logger.info(
        f"[Thành công]: Đã check-in số liệu cho thiết bị {device_id}"
    )

    print(
        f"[Thành công]: Đã cập nhật chỉ số cho thiết bị {device_id}"
    )


def trigger_overload_alert(devices_list):
    """Kích hoạt cảnh báo quá tải."""

    logger.debug("Kiểm tra trạng thái overload")

    if not devices_list:
        print("Danh sách thiết bị rỗng!")
        return

    device_id = input(
        "Nhập mã thiết bị cần kích hoạt cảnh báo: "
    ).strip()

    device = find_device_by_id(
        devices_list,
        device_id
    )

    if device is None:
        print(
            "[Lỗi] (ERR-E01): "
            "Mã thiết bị này không tồn tại trong danh sách hệ thống!"
        )
        return

    if device["status"] == "Overload":
        print(
            "[Lỗi] (ERR-E04): "
            "Thao tác bị hủy! Thiết bị này đã được kích hoạt "
            "trạng thái OVERLOAD từ trước!"
        )
        return

    consumption = (
        device["new_index"] -
        device["old_index"]
    )

    if consumption > 5000:
        device["status"] = "Overload"

        logger.warning(
            f"[Cảnh báo]: Thiết bị {device_id} đã vượt ngưỡng "
            f"tiêu thụ an toàn ({consumption} kWh)"
        )

        print(
            f"[Thành công]: Thiết bị {device_id} "
            f"đã được chuyển sang trạng thái OVERLOAD"
        )

    else:
        print(
            "Thiết bị chưa vượt ngưỡng tiêu thụ 5000 kWh."
        )


def calculate_energy_financials(devices_list):
    """
    Tính toán tài chính năng lượng.

    Returns:
        tuple:
        (
            total_kwh,
            discount_percent,
            total_cost_after_discount
        )
    """

    logger.debug(
        f"Đang tính toán chi phí năng lượng cho "
        f"{len(devices_list)} thiết bị"
    )

    if not devices_list:
        return 0.0, 0.0, 0.0

    total_kwh = 0

    for device in devices_list:
        total_kwh += (
            device["new_index"] -
            device["old_index"]
        )

    total_cost = total_kwh * PRICE_PER_KWH

    discount_percent = 0

    if total_kwh >= DISCOUNT_THRESHOLD:
        discount_percent = 3

    discount_amount = (
        total_cost *
        (discount_percent / 100)
    )

    final_cost = total_cost - discount_amount

    return (
        total_kwh,
        discount_percent,
        final_cost
    )


def show_financial_report(devices_list):
    """Hiển thị báo cáo."""

    total_kwh, discount, final_cost = (
        calculate_energy_financials(
            devices_list
        )
    )

    print("\n===== BÁO CÁO NĂNG LƯỢNG =====")
    print(
        f"Tổng điện năng tiêu thụ: "
        f"{total_kwh:,.2f} kWh"
    )
    print(
        f"Chiết khấu áp dụng: "
        f"{discount}%"
    )
    print(
        f"Tổng tiền sau chiết khấu: "
        f"{final_cost:,.0f} VND"
    )


def show_menu():
    """Hiển thị menu."""

    print("\n===== SMART ENERGY MONITOR =====")
    print("1. Xem danh sách thiết bị")
    print("2. Cập nhật chỉ số điện")
    print("3. Kích hoạt cảnh báo quá tải")
    print("4. Tính tổng điện & chi phí")
    print("5. Thoát")


def main():
    """Hàm điều phối chính."""

    devices_list = [
        {
            "id": "M01",
            "location": "Mechanical Shop A",
            "old_index": 10000,
            "new_index": 16000,
            "status": "Normal"
        },
        {
            "id": "M02",
            "location": "Mechanical Shop B",
            "old_index": 20000,
            "new_index": 26000,
            "status": "Normal"
        },
        {
            "id": "M03",
            "location": "Assembly Area",
            "old_index": 5000,
            "new_index": 8000,
            "status": "Normal"
        }
    ]

    while True:

        show_menu()

        try:
            choice = int(
                input(
                    "Nhập lựa chọn của bạn: "
                )
            )

            if choice == 1:
                show_devices(devices_list)

            elif choice == 2:
                update_indices(devices_list)

            elif choice == 3:
                trigger_overload_alert(
                    devices_list
                )

            elif choice == 4:
                show_financial_report(
                    devices_list
                )

            elif choice == 5:
                print("Tạm biệt!")
                break

            else:
                raise ValueError

        except ValueError:
            logger.error(
                "[Lỗi]: Người dùng nhập sai menu"
            )

            print(
                "[Lỗi] (ERR-E05): "
                "Lựa chọn sai! Vui lòng nhập đúng số "
                "thứ tự chức năng từ 1 đến 5!"
            )


if __name__ == "__main__":
    main()