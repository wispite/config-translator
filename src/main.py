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
    args = create_parser().parse_args()

    input_path = Path(args.input)
    output_path = Path(args.output)

    if not input_path.exists():
        print(f"Error: input file '{input_path}' does not exist")
        return 1

    if not input_path.is_file():
        print(f"Error: '{input_path}' is not a file")
        return 1

    if input_path.resolve() == output_path.resolve():
        print("Error: input and output files must be different")
        return 1

    if not output_path.parent.exists():
        print(
            f"Error: output directory '{output_path.parent}' "
            f"does not exist"
        )
        return 1

    try:
        source = input_path.read_text(encoding="utf-8")
        result = translate(source)
        output_path.write_text(result, encoding="utf-8")

    except (OSError, UnicodeError) as error:
        print(f"File error: {error}")
        return 1

    except TranslatorError as error:
        print(f"Translation error: {error}")
        return 1

    print("Translation completed successfully!")
    print(f"Input: {input_path}")
    print(f"Output: {output_path}")

    return 0


if __name__ == "__main__":
    sys.exit(main())
