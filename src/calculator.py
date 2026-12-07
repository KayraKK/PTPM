import math


class TriangleCalculator:
    EPS = 1e-9

    def calculate(self, raw_a, raw_b, raw_c) -> tuple[str, list[tuple[int, int]], str]:
        try:
            a, b, c = float(raw_a), float(raw_b), float(raw_c)
        except (ValueError, TypeError) as e:
            return "", [(-2, -2)] * 3, f"Ошибка ввода: Некорректные символы. {str(e)}"

        if a <= 0 or b <= 0 or c <= 0:
            return "", [(-1, -1)] * 3, "не треугольник (стороны должны быть больше 0)"

        if (a + b <= c + self.EPS) or (a + c <= b + self.EPS) or (b + c <= a + self.EPS):
            return "", [(-1, -1)] * 3, "не треугольник (нарушено неравенство треугольника)"

        if a == b == c:
            type_str = "равносторонний"
        elif a == b or a == c or b == c:
            type_str = "равнобедренный"
        else:
            type_str = "разносторонний"

        # Расчет координат из вашей ЛР №1
        cx = (a * a + b * b - c * c) / (2 * a)
        cy = math.sqrt(max(0.0, b * b - cx * cx))
        xs, ys = [0, a, cx], [0, 0, cy]

        w, h = max(xs) - min(xs), max(ys) - min(ys)
        s = 80 / max(w, h)
        ox, oy = (100 - w * s) / 2, (100 - h * s) / 2

        coords = [(int((x - min(xs)) * s + ox), int((y - min(ys)) * s + oy)) for x, y in zip(xs, ys)]
        return type_str, coords, ""