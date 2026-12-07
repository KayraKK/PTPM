import logging
from src.calculator import TriangleCalculator
from src.database import TriangleDatabase
from src.user_interface import BaseUserInterface
from src.external_service import BaseExternalService




class TriangleController:
    def __init__(
        self,
        calculator: TriangleCalculator,
        db: TriangleDatabase,
        ui: BaseUserInterface,
        external_service: BaseExternalService
    ):
        self.calculator = calculator
        self.db = db
        self.ui = ui
        self.external_service = external_service

    def run_once(self) -> str:
        logging.info("Новая проверка")
        raw_a, raw_b, raw_c = self.ui.get_sides()
        logging.info(f"Пользователь ввёл стороны: a={raw_a}, b={raw_b}, c={raw_c}")

        record = self.db.get_record(raw_a, raw_b, raw_c)

        if record is None:
            type_str, coords, error_msg = self.calculator.calculate(raw_a, raw_b, raw_c)
            self.db.add_record(raw_a, raw_b, raw_c, type_str, error_msg)
            if error_msg:
                result_str = f"Ошибка: {error_msg} | Код: {coords}"
            else:
                result_str = f"Тип: {type_str} | Координаты: {coords}"
        else:
            type_str, error_msg = record
            if error_msg:
                result_str = f"Из БД -> Ошибка: {error_msg}"
            else:
                result_str = f"Из БД -> Тип: {type_str}"

        logging.info(f"Итоговый результат: {result_str}")
        self.external_service.send_data(result_str)
        return result_str
