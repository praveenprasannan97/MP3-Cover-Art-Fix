import os
import io
import shutil
from pathlib import Path

from mutagen.id3 import ID3, APIC
from mutagen.mp3 import MP3
from PIL import Image

# pip install mutagen Pillow

# ==========================================================
# SETTINGS
# ==========================================================

MAX_SIZE = (640, 640)
OUTPUT_FOLDER = "Converted_mp3"
JPEG_QUALITY = 90

# Folder containing this Python script
BASE_DIR = Path(__file__).resolve().parent

# Destination folder
OUTPUT_DIR = BASE_DIR / OUTPUT_FOLDER


# ==========================================================
# COUNTERS
# ==========================================================

total_found = 0
cover_converted = 0
no_cover_art = 0
skipped = 0
failed = 0

# Store failed filenames and reasons
failed_files = []


# ==========================================================
# CONVERT COVER ART
# ==========================================================

def convert_cover_art(image_data):

    try:

        if not image_data:
            raise ValueError("Artwork data is empty")

        # Open embedded artwork
        image = Image.open(io.BytesIO(image_data))

        # Verify that image is valid
        image.verify()

        # Reopen image after verification
        image = Image.open(io.BytesIO(image_data))

        # Convert to RGB
        if image.mode in ("RGBA", "LA", "P"):

            image = image.convert("RGBA")

            # White background for transparent images
            background = Image.new(
                "RGB",
                image.size,
                (255, 255, 255)
            )

            background.paste(
                image,
                mask=image.getchannel("A")
            )

            image = background

        else:

            image = image.convert("RGB")

        # Resize while maintaining aspect ratio
        image.thumbnail(
            MAX_SIZE,
            Image.Resampling.LANCZOS
        )

        # Save as JPG in RAM
        output = io.BytesIO()

        image.save(
            output,
            format="JPEG",
            quality=JPEG_QUALITY,
            optimize=True
        )

        return output.getvalue()

    except Exception as e:

        raise Exception(f"Cover conversion failed: {e}")


# ==========================================================
# PROCESS MP3
# ==========================================================

def process_mp3(source_file, destination_file):

    global cover_converted
    global no_cover_art
    global skipped
    global failed

    try:

        # IMPORTANT:
        # Check destination BEFORE reading or processing source
        if destination_file.exists():

            skipped += 1

            print(
                f"[SKIPPED] "
                f"{source_file.relative_to(BASE_DIR)}"
            )

            return

        # Create destination subfolder
        destination_file.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        # Read MP3 tags
        audio = MP3(source_file, ID3=ID3)

        tags = audio.tags

        # No ID3 tags
        if tags is None:

            shutil.copy2(source_file, destination_file)

            no_cover_art += 1

            print(
                f"[NO COVER] "
                f"{source_file.relative_to(BASE_DIR)}"
            )

            return

        # Find embedded artwork
        artwork = None

        for tag in tags.values():

            if isinstance(tag, APIC):

                artwork = tag
                break

        # No artwork found
        if artwork is None:

            shutil.copy2(source_file, destination_file)

            no_cover_art += 1

            print(
                f"[NO COVER] "
                f"{source_file.relative_to(BASE_DIR)}"
            )

            return

        # ==================================================
        # CONVERT ARTWORK
        # ==================================================

        try:

            new_image_data = convert_cover_art(artwork.data)

        except Exception as e:

            # Invalid or corrupted artwork
            # Copy original MP3 unchanged

            shutil.copy2(
                source_file,
                destination_file
            )

            no_cover_art += 1

            print(
                f"[NO VALID COVER] "
                f"{source_file.relative_to(BASE_DIR)}"
            )

            print(f"               Reason: {e}")

            return

        # ==================================================
        # COPY MP3 AND REPLACE ARTWORK
        # ==================================================

        # Copy original MP3 to destination
        # Original file is never modified

        shutil.copy2(
            source_file,
            destination_file
        )

        # Open destination MP3
        output_audio = MP3(
            destination_file,
            ID3=ID3
        )

        if output_audio.tags is None:
            output_audio.add_tags()

        # Remove existing embedded artwork
        output_audio.tags.delall("APIC")

        # Add converted JPG artwork
        output_audio.tags.add(
            APIC(
                encoding=3,
                mime="image/jpeg",
                type=3,
                desc="Cover",
                data=new_image_data
            )
        )

        # Save destination MP3
        output_audio.save()

        cover_converted += 1

        print(
            f"[CONVERTED] "
            f"{source_file.relative_to(BASE_DIR)}"
        )

    except Exception as e:

        failed += 1

        # Store failed filename and error reason
        failed_files.append({

            "file": str(
                source_file.relative_to(BASE_DIR)
            ),

            "reason": str(e)

        })

        # Remove incomplete destination file if created
        if destination_file.exists():

            try:

                destination_file.unlink()

            except OSError:

                pass

        print(
            f"[FAILED] "
            f"{source_file.relative_to(BASE_DIR)}"
        )

        print(f"         Reason: {e}")


# ==========================================================
# MAIN SCAN
# ==========================================================

def main():

    global total_found

    print("=" * 65)
    print("                  MP3 ALBUM ART CONVERTER")
    print("=" * 65)

    print(f"\nSource folder : {BASE_DIR}")
    print(f"Output folder : {OUTPUT_DIR}\n")

    # Create output folder
    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    # Find MP3 files recursively
    mp3_files = []

    for root, dirs, files in os.walk(BASE_DIR):

        # Do not scan output folder
        dirs[:] = [
            d for d in dirs
            if Path(root, d).resolve() != OUTPUT_DIR.resolve()
        ]

        for filename in files:

            if filename.lower().endswith(".mp3"):

                mp3_files.append(
                    Path(root) / filename
                )

    total_found = len(mp3_files)

    print(f"Total MP3 files found: {total_found}\n")

    print("-" * 65)

    # Process each MP3
    for index, source_file in enumerate(
        mp3_files,
        start=1
    ):

        # Preserve original folder structure
        relative_path = source_file.relative_to(BASE_DIR)

        destination_file = OUTPUT_DIR / relative_path

        print(
            f"\n[{index}/{total_found}] Processing..."
        )

        process_mp3(
            source_file,
            destination_file
        )

    # ======================================================
    # FINAL SUMMARY
    # ======================================================

    print("\n")

    print("=" * 65)
    print("                       FINAL SUMMARY")
    print("=" * 65)

    print(f"Total MP3 files found        : {total_found}")
    print(f"Cover arts converted        : {cover_converted}")
    print(f"MP3 files without valid art : {no_cover_art}")
    print(f"Files skipped               : {skipped}")
    print(f"Files failed                : {failed}")

    print("-" * 65)

    # Display failed files
    if failed_files:

        print("\nFAILED FILES:")
        print("-" * 65)

        for index, item in enumerate(
            failed_files,
            start=1
        ):

            print(f"\n{index}. {item['file']}")

            print(
                f"   Reason: {item['reason']}"
            )

    else:

        print("\nNo files failed!")

    print("\n" + "=" * 65)

    print(f"Output location: {OUTPUT_DIR}")

    print("=" * 65)


# ==========================================================
# RUN
# ==========================================================

if __name__ == "__main__":

    try:

        main()

    except Exception as e:

        print(f"\nUnexpected error: {e}")

    finally:

        input("\nPress ENTER to exit...")
