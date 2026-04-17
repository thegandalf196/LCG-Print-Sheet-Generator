# LCG Print Sheet Generator

Small Python scripts for laying out card images on printable A4 PDF sheets.

Use `script3.py` if you just want the current version. The other two scripts are older steps of the same tool and are kept here for reference.

## Files

- `script.py`: basic 3x3 A4 layout.
- `script2.py`: adds cropping and spacing.
- `script3.py`: command-line version with optional card backs.
- `Backs/`: card back images used by `script3.py`.

## Requirements

- Python 3.9+
- Pillow

Install Pillow with:

```bash
python3 -m pip install -r requirements.txt
```

## How It Works

Put your front card images in one folder, then run the script against that folder.

- Images are processed in groups of 3.
- Each card is repeated 3 times, making a 3x3 sheet.
- `script2.py` and `script3.py` crop a fixed border before resizing.
- `script3.py` can add a second page with matching card backs.

## Usage

Use `.jpg` files from the current directory:

```bash
python3 script3.py
```

Use images from another directory:

```bash
python3 script3.py /path/to/front-images
```

Use `.png` files instead:

```bash
python3 script3.py . --extension .png
```

Add player backs:

```bash
python3 script3.py --back-player
```

Add encounter backs:

```bash
python3 script3.py --back-encounter
```

Change the output prefix:

```bash
python3 script3.py --output-prefix heroes
```

Generated files look like this:

- `output_1.pdf`
- `output_2.pdf`
- `output_1_player.pdf`
- `output_1_encounter.pdf`

## Notes

- `script3.py` accepts both `Backs/` and `backs/`.
- If no front images are found, the script prints a message and exits.
- Generated PDFs are ignored by `.gitignore`.
