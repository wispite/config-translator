
"""Command-line interface for the configuration translator."""

import argparse
import sys
from pathlib import Path

try:
    from .translator import translate
    from .errors import TranslatorError
except ImportError:
    from translator import translate
    from errors import TranslatorError


def create_parser():
    """Create the command-line argument parser."""
    parser = argparse.ArgumentParser(
        description="Configuration language to TOML translator"
    )
    parser.add_argument(
        "-i",
        "--input",
        required=True,
        help="Path to input configuration file",
    )
    parser.add_argument(
        "-o",
        "--output",
        required=True,
        help="Path to output TOML file",
    )
    return parser


def validate_paths(input_path, output_path):
    """Validate input and output file paths."""
    if not input_path.exists():
        raise FileNotFoundError(
            f"Input file '{input_path}' does not exist"
        )

    if not input_path.is_file():
        raise ValueError(f"'{input_path}' is not a file")

    if input_path.resolve() == output_path.resolve():
        raise ValueError("Input and output files must be different")

    if not output_path.parent.exists():
        raise FileNotFoundError(
            f"Output directory '{output_path.parent}' does not exist"
        )


def translate_files(input_path, output_path):
    """Read configuration, translate it, and write TOML."""
    source = input_path.read_text(encoding="utf-8")
    result = translate(source)
    output_path.write_text(result, encoding="utf-8")


def run():
    """Execute the command-line translation workflow."""
    args = create_parser().parse_args()
    input_path = Path(args.input)
    output_path = Path(args.output)

    try:
        validate_paths(input_path, output_path)
        translate_files(input_path, output_path)
    except (OSError, UnicodeError, ValueError, TranslatorError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1

    print("Translation completed successfully!")
    print(f"Input: {input_path}")
    print(f"Output: {output_path}")
    return 0


def main():
    """Run the application entry point."""
    return run()


if __name__ == "__main__":
    sys.exit(main())
