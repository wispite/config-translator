try:
    from .parser import Number, Array, Reference
    from .errors import SemanticError
except ImportError:
    from parser import Number, Array, Reference
    from errors import SemanticError


class ConstantResolver:

    def __init__(self, program):
        self.declarations = {}

        for declaration in program.declarations:
            name = declaration.name

            if name in self.declarations:
                previous = self.declarations[name]

                raise SemanticError(
                    f"Duplicate constant '{name}' "
                    f"at line {declaration.line}, column {declaration.column}; "
                    f"first declared at line {previous.line}"
                )

            self.declarations[name] = declaration

        self.values = {}
        self.visiting = []

    def resolve(self):
        for name in self.declarations:
            self.evaluate_name(name)

        return self.values

    def evaluate_name(self, name):
        if name in self.values:
            return self.values[name]

        if name not in self.declarations:
            raise SemanticError(
                f"Undefined constant '{name}'"
            )

        if name in self.visiting:
            cycle_start = self.visiting.index(name)
            cycle = self.visiting[cycle_start:] + [name]

            raise SemanticError(
                "Circular dependency: " + " -> ".join(cycle)
            )

        self.visiting.append(name)

        declaration = self.declarations[name]

        try:
            value = self.evaluate_value(declaration.value)
            self.values[name] = value
        finally:
            self.visiting.pop()

        return value

    def evaluate_value(self, value):
        if isinstance(value, Number):
            return value.value

        if isinstance(value, Array):
            return [
                self.evaluate_value(item)
                for item in value.values
            ]

        if isinstance(value, Reference):
            return self.evaluate_name(value.name)

        raise SemanticError(
            f"Unsupported value type: {type(value).__name__}"
        )


def resolve_constants(program):
    resolver = ConstantResolver(program)
    return resolver.resolve()
