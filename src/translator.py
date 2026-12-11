
"""Semantic analysis and TOML generation."""

try:
    from .parser import Number, Array, Reference, parse
    from .errors import SemanticError
except ImportError:
    from parser import Number, Array, Reference, parse
    from errors import SemanticError


class ConstantResolver:
    """Resolve named constants and evaluate their values."""

    def __init__(self, program):
        """Initialize constant declarations and evaluation state."""
        self.declarations = {}
        self.values = {}
        self.visiting = []

        for declaration in program.declarations:
            self.add_declaration(declaration)

    def add_declaration(self, declaration):
        """Register a declaration and reject duplicate names."""
        name = declaration.name

        if name in self.declarations:
            previous = self.declarations[name]
            raise SemanticError(
                f"Duplicate constant '{name}' at line "
                f"{declaration.line}, column {declaration.column}; "
                f"first declared at line {previous.line}"
            )

        self.declarations[name] = declaration

    def resolve(self):
        """Evaluate every declared constant."""
        for name in self.declarations:
            self.evaluate_name(name)

        return self.values

    def evaluate_name(self, name):
        """Resolve a constant, detecting undefined names and cycles."""
        if name in self.values:
            return self.values[name]

        if name not in self.declarations:
            raise SemanticError(f"Undefined constant '{name}'")

        if name in self.visiting:
            self.raise_circular_dependency(name)

        self.visiting.append(name)

        try:
            declaration = self.declarations[name]
            value = self.evaluate_value(declaration.value)
            self.values[name] = value
            return value
        finally:
            self.visiting.pop()

    def raise_circular_dependency(self, name):
        """Raise an error describing a circular reference."""
        start = self.visiting.index(name)
        cycle = self.visiting[start:] + [name]

        raise SemanticError(
            "Circular dependency: " + " -> ".join(cycle)
        )

    def evaluate_value(self, value):
        """Evaluate an AST value into a Python value."""
        if isinstance(value, Number):
            return value.value

        if isinstance(value, Array):
            return self.evaluate_array(value)

        if isinstance(value, Reference):
            return self.evaluate_name(value.name)

        raise SemanticError(
            f"Unsupported value type: {type(value).__name__}"
        )

    def evaluate_array(self, array):
        """Evaluate all elements of an array."""
        return [
            self.evaluate_value(item)
            for item in array.values
        ]


def resolve_constants(program):
    """Resolve all declared constants in a parsed program."""
    return ConstantResolver(program).resolve()


def evaluate_expressions(program, constants):
    """Evaluate standalone expressions using resolved constants."""
    resolver = ConstantResolver(program)
    resolver.values.update(constants)

    return [
        resolver.evaluate_value(expression)
        for expression in program.expressions
    ]


def format_toml_value(value):
    """Format supported Python values as TOML literals."""
    if isinstance(value, int):
        return str(value)

    if isinstance(value, list):
        return format_toml_array(value)

    raise SemanticError(
        f"Cannot convert value to TOML: {type(value).__name__}"
    )


def format_toml_array(values):
    """Format a list as a TOML array."""
    items = [format_toml_value(item) for item in values]
    return "[" + ", ".join(items) + "]"


def generate_toml(values):
    """Generate TOML assignments with automatic variable names."""
    lines = [
        f"u{index} = {format_toml_value(value)}"
        for index, value in enumerate(values, start=1)
    ]

    return "\n".join(lines) + ("\n" if lines else "")


def translate(source):
    """Translate configuration source into TOML."""
    program = parse(source)
    constants = resolve_constants(program)
    values = evaluate_expressions(program, constants)

    return generate_toml(values)
