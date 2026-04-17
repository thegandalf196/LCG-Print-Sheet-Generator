import os

from PIL import Image

# Constants for the card size at 600 DPI without bleed
CARD_WIDTH = 1500  # in pixels
CARD_HEIGHT = 2076  # in pixels
BORDER = 75  # The assumed bleed border in pixels

# Spacing between cards on the A4 layout
SPACING_X = 50  # Horizontal spacing in pixels
SPACING_Y = 50  # Vertical spacing in pixels

def create_a4_collage(image_files, start_index, output_path):
    """
    Creates an A4 collage on a PDF page from a list of image files starting at start_index,
    cropping them to the card size to remove bleeds, and spacing them apart.
    """
    A4_SIZE = (2480, 3508)  # A4 at 300dpi: 2480 pixels x 3508 pixels
    montage = Image.new('RGB', A4_SIZE, 'white')

    # Calculate the size of each card image on the A4 layout, considering the spacing
    thumb_width = (A4_SIZE[0] - 4 * SPACING_X) // 3
    thumb_height = (A4_SIZE[1] - 4 * SPACING_Y) // 3
    x_offset = SPACING_X
    y_offset = SPACING_Y

    for i in range(9):  # We need to place 9 images (3 unique images, each repeated 3 times)
        img_index = start_index + (i // 3)  # Integer division to repeat each image 3 times
        if img_index < len(image_files):
            img = Image.open(image_files[img_index])
            width, height = img.size

            # Crop the image to the size of the card with bleed removed
            img = img.crop((BORDER, BORDER, width - BORDER, height - BORDER))

            # Resize image to fit the grid with spacing
            img = img.resize((thumb_width, thumb_height))
            montage.paste(img, (x_offset, y_offset))
            
            x_offset += thumb_width + SPACING_X
            if (i + 1) % 3 == 0:  # Move to next row after every 3 images
                x_offset = SPACING_X
                y_offset += thumb_height + SPACING_Y
        else:
            break  # No more images to process

    montage.save(output_path, "PDF", resolution=300.0)


def generate_collages(directory, extension=".jpg"):
    """
    Finds all image files with the specified extension in the given directory,
    and generates as many PDFs as needed, placing each image exactly three times in total across all PDFs,
    cropping them to the card size and spacing them apart.
    """
    image_files = [
        os.path.join(directory, file)
        for file in os.listdir(directory)
        if file.lower().endswith(extension)
    ]
    image_files.sort()  # Optional: sort files by name

    num_files = len(image_files)
    if num_files == 0:
        print(f"No image files with extension '{extension}' were found in {directory}.")
        return 0

    pdf_count = 0  # Counter for output PDF files

    # Process batches of 3 unique images at a time
    for start in range(0, num_files, 3):
        output_path = f"output_{pdf_count + 1}.pdf"
        create_a4_collage(image_files, start, output_path)
        pdf_count += 1

    print(f"Generated {pdf_count} PDF files, each with up to 3 unique images displayed in a 3x3 grid with spacing.")
    return pdf_count


if __name__ == "__main__":
    generate_collages(".")
