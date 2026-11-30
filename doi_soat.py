"""Nghiệp vụ đối soát giao dịch cuối ngày giữa hệ thống cổng thanh toán VNPAY và sao kê ngân hàng.

Mỗi giao dịch là một list: [mã giao dịch, số tiền (đồng)]. Trong mỗi sổ, mã không trùng nhau;
thứ tự trong sổ là thứ tự ghi nhận, không xếp theo mã.
"""
import timeit

SAMPLE_SYSTEM = [["VP1001", 150000], ["VP1002", 2300000], ["VP1003", 89000], ["VP1005", 560000], ["VP1006", 1200000]]
SAMPLE_BANK = [["VP1006", 1200000], ["VP1001", 150000], ["VP1003", 98000], ["VP1004", 45000], ["VP1002", 2300000]]


def make_books():
    """Có sẵn. Trả về (bản sao sổ hệ thống, bản sao sao kê ngân hàng)."""
    return [tx[:] for tx in SAMPLE_SYSTEM], [tx[:] for tx in SAMPLE_BANK]


def make_big_books(n):
    """Có sẵn. Hai sổ giả lập khoảng n giao dịch, có vài giao dịch thiếu và lệch tiền, thứ tự xáo trộn."""
    system = [[f"VP{(k * 7919) % (n + 17):07d}", 10000 + k] for k in range(n)]
    bank = [[code, amount + (1 if k % 97 == 0 else 0)] for k, (code, amount) in enumerate(system) if k % 50]
    bank.reverse()
    return system, bank


def money(amount):
    """Có sẵn. 2300000 -> "2.300.000đ"."""
    return f"{amount:,}".replace(",", ".") + "đ"


def add_tx(book, code_text, amount_text):
    """Thêm giao dịch vào cuối sổ, trả về giao dịch. Lỗi (sổ giữ nguyên):
    "Mã giao dịch phải gồm VP và 4 chữ số trở lên", "Mã <MÃ> đã có trong sổ", "Số tiền phải là số nguyên dương"."""
    code = code_text.strip().upper()
    suffix = code[2:]
    if not code.startswith("VP") or len(suffix) < 4 or not (suffix.isascii() and suffix.isdigit()):
        raise ValueError("Mã giao dịch phải gồm VP và 4 chữ số trở lên")

    # Kiểm tra trùng mã trong sổ hiện tại
    for tx_code, _ in book:
        if tx_code == code:
            raise ValueError(f"Mã {code} đã có trong sổ")

    amount_str = amount_text.strip()
    if not (amount_str.isascii() and amount_str.isdigit()):
        raise ValueError("Số tiền phải là số nguyên dương")
    amount = int(amount_str)
    if amount <= 0:
        raise ValueError("Số tiền phải là số nguyên dương")

    tx = [code, amount]
    book.append(tx)
    return tx


def summary(book):
    """(số giao dịch, tổng tiền)."""
    total = sum(amount for _, amount in book)
    return len(book), total


def reconcile_v1(system, bank):
    """Giải pháp 1. Trả về bộ (mã chỉ có ở hệ thống, mã chỉ có ở ngân hàng, list bộ (mã, tiền hệ thống, tiền ngân hàng)
    của các giao dịch lệch tiền); ba list đều xếp tăng dần theo mã; không làm đổi system, bank."""
    only_sys = []
    only_bank = []
    diff = []

    # So từng giao dịch ở hệ thống với toàn bộ sổ ngân hàng
    for s_code, s_amount in system:
        found = False
        for b_code, b_amount in bank:
            if b_code == s_code:
                found = True
                if s_amount != b_amount:
                    diff.append((s_code, s_amount, b_amount))
                break
        if not found:
            only_sys.append(s_code)

    # Tìm giao dịch chỉ có ở ngân hàng
    for b_code, _ in bank:
        found = False
        for s_code, _ in system:
            if s_code == b_code:
                found = True
                break
        if not found:
            only_bank.append(b_code)

    only_sys.sort()
    only_bank.sort()
    diff.sort()
    return only_sys, only_bank, diff


def reconcile_v2(system, bank):
    """Giải pháp 2: cùng đầu ra với reconcile_v1, cách làm khác và nhanh hơn rõ rệt khi sổ lớn."""
    # Đưa sổ ngân hàng vào dict để tra cứu O(1) mà không làm đổi list gốc
    bank_map = {code: amount for code, amount in bank}
    only_sys = []
    diff = []

    for s_code, s_amount in system:
        if s_code in bank_map:
            b_amount = bank_map.pop(s_code)
            if s_amount != b_amount:
                diff.append((s_code, s_amount, b_amount))
        else:
            only_sys.append(s_code)

    only_bank = sorted(bank_map.keys())
    only_sys.sort()
    diff.sort()
    return only_sys, only_bank, diff


def benchmark(sizes, number=1):
    """Với từng n trong sizes, trên make_big_books(n): đo bằng timeit thời gian một lần reconcile_v1 và reconcile_v2 (ms).
    Trả về list bộ (n, ms giải pháp 1, ms giải pháp 2)."""
    results = []
    for n in sizes:
        system, bank = make_big_books(n)
        ms_v1 = timeit.timeit(lambda: reconcile_v1(system, bank), number=number) / number * 1000
        ms_v2 = timeit.timeit(lambda: reconcile_v2(system, bank), number=number) / number * 1000
        results.append((n, ms_v1, ms_v2))
    return results
