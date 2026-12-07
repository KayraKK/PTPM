import unittest
import unittest
from unittest.mock import MagicMock, patch
from src.calculator import TriangleCalculator
from src.database import TriangleDatabase
from src.user_interface import ConsoleUserInterface, BaseUserInterface
from src.external_service import EmailExternalService, BaseExternalService
from src.controller import TriangleController


class TestTriangleIntegration(unittest.TestCase):
    def setUp(self):
        # База данных в оперативной памяти для полной изоляции тестов
        self.db = TriangleDatabase(":memory:")
        self.calculator = TriangleCalculator()

    def tearDown(self):
        self.db.close()

    # 1. Модульный тест БД (добавление, получение, удаление)
    def test_database_crud(self):
        self.db.add_record("3", "4", "5", "разносторонний", "")
        self.assertEqual(self.db.get_record("3", "4", "5"), ("разносторонний", ""))

        self.db.delete_record("3", "4", "5")
        self.assertIsNone(self.db.get_record("3", "4", "5"))

    # 2. Модульный тест UI с заглушкой для input()
    @patch("builtins.input", side_effect=["5", "5", "5"])
    def test_console_ui_with_mock_input(self, mock_input):
        ui = ConsoleUserInterface()
        self.assertEqual(ui.get_sides(), ("5", "5", "5"))
        self.assertEqual(mock_input.call_count, 3)

    # 3. Модульный тест имитации стороннего сервиса
    def test_external_service_direct(self):
        service = EmailExternalService()
        self.assertTrue(service.send_data("Тестовое сообщение"))

    # 4. Интеграционный тест 1: новых данных нет в БД -> расчет -> запись в БД -> отправка
    def test_integration_new_triangle_flow(self):
        mock_ui = MagicMock(spec=BaseUserInterface)
        mock_ui.get_sides.return_value = ("3", "3", "3")

        mock_service = MagicMock(spec=BaseExternalService)

        controller = TriangleController(self.calculator, self.db, mock_ui, mock_service)
        result = controller.run_once()

        self.assertIn("Тип: равносторонний", result)
        self.assertIn("Координаты: [(10, 15), (90, 15), (50, 84)]", result)
        # Проверяем, что запись сохранилась в SQLite
        self.assertEqual(self.db.get_record("3", "3", "3"), ("равносторонний", ""))
        # Проверяем отправку во внешний сервис
        mock_service.send_data.assert_called_once_with(result)

    # 5. Интеграционный тест 2: запись УЖЕ есть в БД -> калькулятор не вызывается
    def test_integration_existing_db_record_skips_calculator(self):
        self.db.add_record("5", "5", "8", "равнобедренный", "")

        mock_ui = MagicMock(spec=BaseUserInterface)
        mock_ui.get_sides.return_value = ("5", "5", "8")

        mock_calc = MagicMock(spec=TriangleCalculator)
        mock_service = MagicMock(spec=BaseExternalService)

        controller = TriangleController(mock_calc, self.db, mock_ui, mock_service)
        result = controller.run_once()

        self.assertEqual(result, "Из БД -> Тип: равнобедренный")
        mock_calc.calculate.assert_not_called()
        mock_service.send_data.assert_called_once_with("Из БД -> Тип: равнобедренный")

    # 6. Интеграционный тест 3: некорректный ввод -> сохранение ошибки в БД и отправка
    def test_integration_invalid_input_saved_and_sent(self):
        mock_ui = MagicMock(spec=BaseUserInterface)
        mock_ui.get_sides.return_value = ("abc", "4", "5")

        mock_service = MagicMock(spec=BaseExternalService)

        controller = TriangleController(self.calculator, self.db, mock_ui, mock_service)
        result = controller.run_once()

        self.assertIn("Ошибка ввода: Некорректные символы", result)
        self.assertIn("[(-2, -2), (-2, -2), (-2, -2)]", result)

        saved_type, saved_error = self.db.get_record("abc", "4", "5")
        self.assertEqual(saved_type, "")
        self.assertIn("Ошибка ввода: Некорректные символы", saved_error)
        mock_service.send_data.assert_called_once_with(result)

    # 7. Интеграционный тест 4: повторный запрос с ошибкой берется из БД
    def test_integration_cached_error_from_db(self):
        self.db.add_record("-1", "2", "3", "", "не треугольник (стороны должны быть больше 0)")

        mock_ui = MagicMock(spec=BaseUserInterface)
        mock_ui.get_sides.return_value = ("-1", "2", "3")
        mock_service = MagicMock(spec=BaseExternalService)

        controller = TriangleController(self.calculator, self.db, mock_ui, mock_service)
        result = controller.run_once()

        self.assertEqual(result, "Из БД -> Ошибка: не треугольник (стороны должны быть больше 0)")
        mock_service.send_data.assert_called_once_with(result)


if __name__ == "__main__":
    unittest.main()
