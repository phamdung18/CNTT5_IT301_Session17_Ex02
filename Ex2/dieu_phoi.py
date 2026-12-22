import re
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

_PRIORITY_NAMES = {
    "hỏa tốc": (0, "Hỏa tốc"),
    "nhanh": (1, "Nhanh"),
    "tiêu chuẩn": (2, "Tiêu chuẩn"),
}


def priority_rank(label):
    """Trả hạng ưu tiên; nhãn không hợp lệ trả về -1."""
    if not isinstance(label, str):
        return -1
    item = _PRIORITY_NAMES.get(label.strip().casefold())
    return item[0] if item is not None else -1


def time_to_minutes(text):
    """Đổi HH:MM hợp lệ thành số phút từ đầu ngày, sai trả về -1."""
    if not isinstance(text, str) or re.fullmatch(r"\d{2}:\d{2}", text) is None:
        return -1
    hour = int(text[:2])
    minute = int(text[3:])
    if hour > 23 or minute > 59:
        return -1
    return hour * 60 + minute


def _priority_name(label):
    return _PRIORITY_NAMES[label.strip().casefold()][1]


def dispatch_order(orders):
    """Lọc và xếp đơn bằng Insertion sort, không sửa list đầu vào."""
    if not orders:
        return ["Không có đơn"]

    valid_orders = []
    skipped_orders = []
    for order_code, priority, order_time in orders:
        rank = priority_rank(priority)
        if rank == -1:
            skipped_orders.append(
                f"Bỏ qua {order_code}: mức ưu tiên {priority!r} không hợp lệ"
            )
            continue
        minutes = time_to_minutes(order_time)
        if minutes == -1:
            skipped_orders.append(f"Bỏ qua {order_code}: giờ {order_time!r} không hợp lệ")
            continue
        # Tuple gộp đủ ba quy tắc: hạng, giờ, rồi mã.
        sort_key = (rank, minutes, order_code)
        valid_orders.append((sort_key, order_code, _priority_name(priority), order_time))

    # Insertion sort chỉ dịch phần tử lớn hơn đơn mới; hợp với dữ liệu gần xếp xong.
    for index in range(1, len(valid_orders)):
        current = valid_orders[index]
        position = index - 1
        while position >= 0 and current[0] < valid_orders[position][0]:
            valid_orders[position + 1] = valid_orders[position]
            position -= 1
        valid_orders[position + 1] = current

    result = [
        f"{order_code} | {priority} | {order_time}"
        for _, order_code, priority, order_time in valid_orders
    ]
    return result + skipped_orders


if __name__ == "__main__":
    orders = [
        ("LZ1001", "Tiêu chuẩn", "08:05"),
        ("LZ1002", "Nhanh", "08:20"),
        ("LZ1003", "Hỏa tốc", "08:40"),
        ("LZ1004", "Nhanh", "07:55"),
        ("LZ1005", "Siêu tốc", "09:00"),
        ("LZ1006", "Hỏa tốc", "08:40"),
        ("LZ1007", "Nhanh", "25:10"),
        ("LZ0999", "Hỏa tốc", "08:40"),
    ]
    for line in dispatch_order(orders):
        print(line)
    print(dispatch_order([]))
