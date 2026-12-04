import unittest

from src.parser import (
    parse,
    Number,
    Array,
    Reference,
    ParserError
)


class ParserTests(unittest.TestCase):

    def test_number_declaration(self):
        program = parse("10 -> port;")

        self.assertEqual(len(program.declarations), 1)
        declaration = program.declarations[0]

        self.assertEqual(declaration.name, "port")
        self.assertEqual(declaration.value, Number(10))

    def test_negative_number(self):
        program = parse("-15 -> offset;")

        self.assertEqual(
            program.declarations[0].value,
            Number(-15)
        )

    def test_array(self):
        program = parse("[1, 2, 3] -> values;")

        self.assertEqual(
            program.declarations[0].value,
            Array([Number(1), Number(2), Number(3)])
        )

    def test_nested_array(self):
        program = parse("[[1, 2], [3, 4]] -> matrix;")

        expected = Array([
            Array([Number(1), Number(2)]),
            Array([Number(3), Number(4)])
        ])

        self.assertEqual(
            program.declarations[0].value,
            expected
        )

    def test_empty_array(self):
        program = parse("[] -> values;")

        self.assertEqual(
            program.declarations[0].value,
            Array([])
        )

    def test_reference(self):
        program = parse("@{port} -> server;")

        self.assertEqual(
            program.declarations[0].value,
            Reference("port")
        )

    def test_multiple_declarations(self):
        program = parse(
            "10 -> port;\n"
            "20 -> timeout;\n"
            "[1, 2] -> values;"
        )

        self.assertEqual(len(program.declarations), 3)

    def test_missing_semicolon(self):
        with self.assertRaises(ParserError):
            parse("10 -> port")

    def test_missing_arrow(self):
        with self.assertRaises(ParserError):
            parse("10 port;")

    def test_trailing_comma(self):
        with self.assertRaises(ParserError):
            parse("[1, 2,] -> values;")

    def test_invalid_reference(self):
        with self.assertRaises(ParserError):
            parse("@{port -> server;")

    def test_invalid_array(self):
        with self.assertRaises(ParserError):
            parse("[1 2] -> values;")


if __name__ == "__main__":
    unittest.main()
