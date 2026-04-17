import argparse
from pathlib import Path

from PIL import Image

# Constants for the card layout.
A4_SIZE = (2480, 3508)  # A4 at 300 DPI.
BORDER = 75  # Assumed bleed border in pixels.
SPACING_X = 50  # Horizontal spacing in pixels.
SPACING_Y = 50  # Vertical spacing in pixels.
SUPPORTED_BACK_DIRS = ("Backs", "backs")
BACK_FILENAMES = {
    "Encounter": "Encounter Card Back.jpg",
    "Player": "Player Card Back.jpg",
}


def parse_args():
    parser = argparse.ArgumentParser(
        description="Generate A4 PDF sheets from card images with optional backs."
    )
    parser.add_argument(
        "directory",
        nargs="?",
        default=".",
        help="Directory containing the front card images. Defaults to the current directory.",
    )
    parser.add_argument(
        "-e",
        "--extension",
        default=".jpg",
        help="Front image extension to include. Defaults to .jpg.",
    )
    parser.add_argument(
        "-o",
        "--output-prefix",
        default="output",
        help="Prefix for generated PDF files. Defaults to 'output'.",
    )

    back_group = parser.add_mutually_exclusive_group()
    back_group.add_argument(
        "-be",
        "--back-encounter",
        action="store_true",
        help="Add encounter card backs as the second page of each PDF.",
    )
    back_group.add_argument(
        "-bp",
        "--back-player",
        action="store_true",
        help="Add player card backs as the second page of each PDF.",
    )
    return parser.parse_args()


def normalize_extension(extension):
    return extension if extension.startswith(".") else f".{extension}"


def resolve_back_image(base_directory, back_type):
    filename = BACK_FILENAMES[back_type]
    for directory_name in SUPPORTED_BACK_DIRS:
        candidate = base_directory / directory_name / filename
        if candidate.exists():
            return candidate

    search_paths = ", ".join(
        str(base_directory / directory_name / filename)
        for directory_name in SUPPORTED_BACK_DIRS
    )
    raise FileNotFoundError(
        f"Could not find the requested back image. Checked: {search_paths}"
    )


def list_image_files(directory, extension):
    return sorted(
        path for path in directory.iterdir() if path.is_file() and path.suffix.lower() == extension
    )


def create_a4_collage(image_files, start_index, output_path, back_image_path=None):
    """
    Create an A4 PDF sheet using up to three unique fronts repeated three times each.
    """
    montage_front = Image.new("RGB", A4_SIZE, "white")
    montage_back = Image.new("RGB", A4_SIZE, "white") if back_image_path else None

    thumb_width = (A4_SIZE[0] - 4 * SPACING_X) // 3
    thumb_height = (A4_SIZE[1] - 4 * SPACING_Y) // 3
    resample = Image.Resampling.LANCZOS

    if back_image_path:
        card_back_img = Image.open(back_image_path).convert("RGB")
        card_back_img = card_back_img.resize((thumb_width, thumb_height), resample)
    else:
        card_back_img = None

    for i in range(9):
        img_index = start_index + (i // 3)
        if img_index >= len(image_files):
            break

        img = Image.open(image_files[img_index]).convert("RGB")
        img = img.crop((BORDER, BORDER, img.width - BORDER, img.height - BORDER))
        img = img.resize((thumb_width, thumb_height), resample)

        x_pos = (i % 3) * (thumb_width + SPACING_X) + SPACING_X
        y_pos = (i // 3) * (thumb_height + SPACING_Y) + SPACING_Y
        montage_front.paste(img, (x_pos, y_pos))

        if montage_back and card_back_img:
            montage_back.paste(card_back_img, (x_pos, y_pos))

    if montage_back:
        montage_front.save(
            output_path,
            "PDF",
            resolution=300.0,
            save_all=True,
            append_images=[montage_back],
        )
    else:
        montage_front.save(output_path, "PDF", resolution=300.0)


def generate_collages(directory, extension=".jpg", output_prefix="output", back_type=None):
    image_files = list_image_files(directory, extension)
    if not image_files:
        print(f"No front images with extension '{extension}' were found in {directory}.")
        return 0

    back_image_path = resolve_back_image(directory, back_type) if back_type else None

    pdf_count = 0
    for start in range(0, len(image_files), 3):
        back_suffix = f"_{back_type.lower()}" if back_type else ""
        output_path = directory / f"{output_prefix}_{pdf_count + 1}{back_suffix}.pdf"
        create_a4_collage(image_files, start, output_path, back_image_path)
        pdf_count += 1

    back_label = "no backs" if not back_type else f"{back_type.lower()} backs"
    print(f"Generated {pdf_count} PDF files with card fronts and {back_label}.")
    return pdf_count


def main():
    args = parse_args()
    directory = Path(args.directory).resolve()
    extension = normalize_extension(args.extension).lower()

    back_type = None
    if args.back_encounter:
        back_type = "Encounter"
    elif args.back_player:
        back_type = "Player"

    if not directory.exists():
        raise SystemExit(f"Directory does not exist: {directory}")
    if not directory.is_dir():
        raise SystemExit(f"Path is not a directory: {directory}")

    try:
        generate_collages(
            directory=directory,
            extension=extension,
            output_prefix=args.output_prefix,
            back_type=back_type,
        )
    except FileNotFoundError as exc:
        raise SystemExit(str(exc)) from exc


if __name__ == "__main__":
    main()
