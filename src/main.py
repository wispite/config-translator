import argparse
import sys
from pathlib import Path

from errors import TranslatorError


def create_parser():
    parser = argparse.ArgumentParser(
        description="Configuration language to TOML translator"
    )

    parser.add_argument(
        "-i", "--input",
        required=True,
        help="Path to input configuration file"
    )

    parser.add_argument(
        "-o", "--output",
        required=True,
        help="Path to output TOML file"
    )

    return parser


def main():
    parser = create_parser()
    args = parser.parse_args()

    input_path = Path(args.input)
    output_path = Path(args.output)

    if not input_path.exists():
        print(f"Error: input file '{input_path}' does not exist")
        return 1

    if not input_path.is_file():
        print(f"Error: '{input_path}' is not a file")
        return 1

    if not output_path.parent.exists():
        print(f"Error: output directory '{output_path.parent}' does not exist")
        return 1

    try:
        source = input_path.read_text(encoding="utf-8")
    except OSError as error:
        print(f"Error reading input file: {error}")
        return 1

    print("Configuration loaded successfully!")
    print(f"Input: {input_path}")
    print(f"Output: {output_path}")
    print(f"Source length: {len(source)} characters")

    return 0


if __name__ == "__main__":
    sys.exit(main())
