import unittest

from src.parser import parse
from src.translator import (
    resolve_constants,
    generate_toml,
    translate
)
from src.errors import SemanticError

class TranslatorTests(unittest.TestCase):

    def test_simple_constants(self):
        program = parse(
            "10 -> port;"
            "20 -> timeout;"
        )

        result = resolve_constants(program)

        self.assertEqual(result, {
            "port": 10,
            "timeout": 20
        })

    def test_reference(self):
        program = parse(
            "10 -> port;"
            "@{port} -> server;"
        )

        result = resolve_constants(program)

        self.assertEqual(result["server"], 10)

    def test_forward_reference(self):
        program = parse(
            "@{port} -> server;"
            "8080 -> port;"
        )

        result = resolve_constants(program)

        self.assertEqual(result["server"], 8080)

    def test_array(self):
        program = parse(
            "[1, 2, 3] -> values;"
        )

        result = resolve_constants(program)

        self.assertEqual(result["values"], [1, 2, 3])

    def test_nested_array(self):
        program = parse(
            "[[1, 2], [3, 4]] -> matrix;"
        )

        result = resolve_constants(program)

        self.assertEqual(
            result["matrix"],
            [[1, 2], [3, 4]]
        )

    def test_reference_inside_array(self):
        program = parse(
            "10 -> port;"
            "[1, @{port}, [3, @{port}]] -> values;"
        )

        result = resolve_constants(program)

        self.assertEqual(
            result["values"],
            [1, 10, [3, 10]]
        )

    def test_undefined_constant(self):
        program = parse("@{unknown} -> result;")

        with self.assertRaisesRegex(
            SemanticError, "Undefined constant"
        ):
            resolve_constants(program)

    def test_duplicate_constant(self):
        program = parse(
            "10 -> port;"
            "20 -> port;"
        )

        with self.assertRaisesRegex(
            SemanticError, "Duplicate constant"
        ):
            resolve_constants(program)

    def test_direct_cycle(self):
        program = parse(
            "@{a} -> a;"
        )

        with self.assertRaisesRegex(
            SemanticError, "Circular dependency"
        ):
            resolve_constants(program)

    def test_indirect_cycle(self):
        program = parse(
            "@{b} -> a;"
            "@{c} -> b;"
            "@{a} -> c;"
        )

        with self.assertRaisesRegex(
            SemanticError, "Circular dependency"
        ):
            resolve_constants(program)

    def test_empty_array(self):
        program = parse("[] -> values;")

        result = resolve_constants(program)

        self.assertEqual(result["values"], [])

    def test_generate_toml(self):
        result = generate_toml({
            "port": 8080,
            "workers": 3,
            "values": [1, 2, 3]
        })

        self.assertEqual(
            result,
            "port = 8080\n"
            "workers = 3\n"
            "values = [1, 2, 3]\n"
        )

    def test_generate_nested_array(self):
        result = generate_toml({
            "matrix": [[1, 2], [3, 4]]
        })

        self.assertEqual(
            result,
            "matrix = [[1, 2], [3, 4]]\n"
        )

    def test_translate_complete_program(self):
        source = (
            "8080 -> port;"
            "@{port} -> server;"
            "[1, 2, @{port}] -> values;"
        )

        result = translate(source)

        self.assertEqual(
            result,
            "port = 8080\n"
            "server = 8080\n"
            "values = [1, 2, 8080]\n"
        )

    def test_translate_empty_program(self):
        self.assertEqual(translate(""), "")


if __name__ == "__main__":
    unittest.main()
