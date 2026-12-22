"""Bảng xếp hạng shop theo điểm đánh giá trên Lazada."""


def normalize(code):
    """Có sẵn. Bỏ khoảng trắng hai đầu, đổi sang chữ hoa."""
    return code.strip().upper()


def is_valid_code(code):
    """Có sẵn. Mã shop hợp lệ: SL và đúng 3 chữ số, ví dụ SL101."""
    return len(code) == 5 and code[:2] == "SL" and code[2:].isdigit()


class SellerRanking:
    def __init__(self):
        # _shops luôn được giữ theo thứ tự điểm giảm dần, mã tăng dần.
        self._shops = []
        # Dictionary giúp kiểm tra shop đã tồn tại và lấy điểm trong O(1) trung bình.
        self._by_code = {}

    @staticmethod
    def _comes_before(shop_a, shop_b):
        """Trả về True nếu shop_a phải đứng trước shop_b."""
        code_a, rating_a = shop_a
        code_b, rating_b = shop_b

        if rating_a != rating_b:
            return rating_a > rating_b

        return code_a < code_b

    def _insert_sorted(self, code, rating):
        """Chèn thủ công vào list đã xếp; không dùng list.insert()."""
        new_shop = (code, rating)

        # Binary Search tìm vị trí đầu tiên mà new_shop cần đứng trước.
        left = 0
        right = len(self._shops)

        while left < right:
            middle = (left + right) // 2

            if self._comes_before(self._shops[middle], new_shop):
                left = middle + 1
            else:
                right = middle

        position = left

        # Tạo một ô trống ở cuối rồi dịch các shop sang phải.
        # Phần dịch có thể tốn O(n), nhưng không phải sắp xếp lại cả bảng.
        self._shops.append(None)
        index = len(self._shops) - 1

        while index > position:
            self._shops[index] = self._shops[index - 1]
            index -= 1

        self._shops[position] = new_shop

    @staticmethod
    def _valid_rating(rating):
        """Điểm phải là số (không nhận bool) và nằm trong đoạn [0, 5]."""
        return (
            isinstance(rating, (int, float))
            and not isinstance(rating, bool)
            and 0 <= rating <= 5
        )

    def add(self, code, rating):
        """Thêm shop mới với điểm rating (0 đến 5); trả về thông báo."""
        code = normalize(code)

        # Thứ tự kiểm tra: mã -> điểm -> trùng.
        if not is_valid_code(code):
            return "Mã không hợp lệ: " + code

        if not self._valid_rating(rating):
            return "Điểm không hợp lệ: " + str(rating)

        if code in self._by_code:
            return "Shop đã có: " + code

        self._insert_sorted(code, rating)
        self._by_code[code] = rating

        return "Đã thêm " + code + ": " + str(rating) + " sao"

    def update(self, code, rating):
        """Đổi điểm của shop đã có, giữ bảng đúng thứ tự; trả về thông báo."""
        # Theo yêu cầu nghiệp vụ, kiểm tra điểm trước khi tra cứu shop.
        if not self._valid_rating(rating):
            return "Điểm không hợp lệ: " + str(rating)

        code = normalize(code)

        if code not in self._by_code:
            return "Không có shop " + code

        old_rating = self._by_code[code]

        # Bỏ shop cũ khỏi bảng trước để không còn bản ghi trùng.
        old_index = 0
        while self._shops[old_index][0] != code:
            old_index += 1

        self._shops.pop(old_index)
        self._insert_sorted(code, rating)
        self._by_code[code] = rating

        return (
            "Đã cập nhật " + code + ": "
            + str(old_rating) + " -> " + str(rating) + " sao"
        )

    def top(self, k):
        """List k dòng đầu bảng dạng "1. SL103 4.9 sao"; k <= 0 trả về []."""
        if k <= 0:
            return []

        limit = min(k, len(self._shops))
        result = []

        for index in range(limit):
            code, rating = self._shops[index]
            result.append(
                str(index + 1) + ". " + code + " " + str(rating) + " sao"
            )

        return result

    def rank_of(self, code):
        """Thông báo hạng của shop dạng "SL103 đứng thứ 2/4"."""
        code = normalize(code)

        for index, shop in enumerate(self._shops):
            if shop[0] == code:
                return (
                    code + " đứng thứ " + str(index + 1)
                    + "/" + str(len(self._shops))
                )

        return "Không có shop " + code


if __name__ == "__main__":
    ranking = SellerRanking()
    for code, rating in (("SL101", 4.6), ("SL102", 4.9), (" sl103 ", 4.6), ("SL1A4", 4.0),
                         ("SL104", 5.3), ("SL101", 3.0), ("SL105", 3.8)):
        print(ranking.add(code, rating))
    print("\n".join(ranking.top(3)))
    print(ranking.update("SL105", 4.95))
    print(ranking.update("SL999", 4.0))
    print(ranking.rank_of("sl103"), "|", ranking.rank_of("SL105"))
    print(ranking.top(0), len(ranking.top(10)))
