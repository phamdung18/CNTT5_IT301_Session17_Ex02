from dieu_phoi import dispatch_order, priority_rank, time_to_minutes


def test_priority_rank_normalizes_labels():
    assert priority_rank(" hỏa tốc ") == 0
    assert priority_rank("NHANH") == 1
    assert priority_rank("Tiêu chuẩn") == 2
    assert priority_rank("Siêu tốc") == -1


def test_time_to_minutes_validates_exact_format():
    assert time_to_minutes("08:05") == 485
    assert time_to_minutes("00:00") == 0
    assert time_to_minutes("23:59") == 1439
    assert time_to_minutes("8:05") == -1
    assert time_to_minutes("24:00") == -1
    assert time_to_minutes("07:60") == -1


def test_dispatch_priority_time_and_code():
    orders = [("LZ1002", "Nhanh", "08:20"), ("LZ1003", "Hỏa tốc", "08:40"),
              ("LZ0999", " hỏa tốc ", "08:40"), ("LZ1001", "Tiêu chuẩn", "08:05")]
    assert dispatch_order(orders) == [
        "LZ0999 | Hỏa tốc | 08:40", "LZ1003 | Hỏa tốc | 08:40",
        "LZ1002 | Nhanh | 08:20", "LZ1001 | Tiêu chuẩn | 08:05",
    ]


def test_invalid_orders_are_reported_after_valid_orders():
    orders = [("LZ1005", "Siêu tốc", "09:00"), ("LZ1007", "Nhanh", "25:10"),
              ("LZ1001", "Tiêu chuẩn", "08:05")]
    assert dispatch_order(orders) == [
        "LZ1001 | Tiêu chuẩn | 08:05",
        "Bỏ qua LZ1005: mức ưu tiên 'Siêu tốc' không hợp lệ",
        "Bỏ qua LZ1007: giờ '25:10' không hợp lệ",
    ]


def test_empty_and_source_unchanged():
    orders = [("LZ1", "Hỏa tốc", "08:00")]
    original = list(orders)
    assert dispatch_order([]) == ["Không có đơn"]
    assert dispatch_order(orders) == ["LZ1 | Hỏa tốc | 08:00"]
    assert orders == original
