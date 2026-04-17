import os

from PIL import Image


def create_a4_collage(image_files, start_index, output_path):
    """
    Creates an A4 collage on a PDF page from a list of image files starting at start_index.
    Each image appears exactly once per page, three images per page, each repeated in three slots of a 3x3 grid.
    """
    A4_SIZE = (2480, 3508)  # A4 at 300dpi: 2480 pixels x 3508 pixels
    montage = Image.new('RGB', A4_SIZE, 'white')

    thumb_size = (A4_SIZE[0] // 3, A4_SIZE[1] // 3)
    x_offset = 0
    y_offset = 0

    for i in range(9):  # We need to place 9 images (3 unique images, each repeated 3 times)
        img_index = start_index + (i // 3)  # Integer division to repeat each image 3 times
        if img_index < len(image_files):
            img = Image.open(image_files[img_index])
            img = img.resize(thumb_size)
            montage.paste(img, (x_offset, y_offset))
            x_offset += thumb_size[0]
            if (i + 1) % 3 == 0:  # Move to next row after every 3 images
                x_offset = 0
                y_offset += thumb_size[1]
        else:
            break  # No more images to process

    montage.save(output_path, "PDF", resolution=300.0)


def generate_collages(directory, extension=".jpg"):
    """
    Finds all image files with the specified extension in the given directory,
    and generates as many PDFs as needed, placing each image exactly three times in total across all PDFs.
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

    for start in range(0, num_files, 3):  # Process batches of 3 unique images at a time
        output_path = f"output_{pdf_count + 1}.pdf"
        create_a4_collage(image_files, start, output_path)
        pdf_count += 1

    print(f"Generated {pdf_count} PDF files, each with up to 3 unique images displayed in a 3x3 grid.")
    return pdf_count


if __name__ == "__main__":
    generate_collages(".")
