"""BỘ ĐIỀU KHIỂN (control): mỗi use case một lớp, tên theo Bảng 5.3."""


class Controller:
    def __init__(self, kho):
        self.kho = kho
