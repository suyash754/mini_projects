import os
import shutil
import zipfile

# --- CONFIGURATION ---
# Your specific desktop path
desktop_path = r"C:\Users\suyas\OneDrive\Desktop"
# The folder where all videos will end up
final_output_folder = os.path.join(desktop_path, "Final_Extracted_Videos")
# A temporary folder to do the messy work (we will delete this later)
temp_work_folder = os.path.join(desktop_path, "Temp_Processing_Zone")

# File types you want to keep (VLC files)
video_extensions = ('.mkv')

def main():
    # 1. Setup Folders
    if not os.path.exists(final_output_folder):
        os.makedirs(final_output_folder)
    if not os.path.exists(temp_work_folder):
        os.makedirs(temp_work_folder)

    print(f"Scanning Desktop: {desktop_path}")
    
    # 2. Find ALL Root Zip files on Desktop and extract to Temp
    # We only look for zips directly on the Desktop to start
    zip_files_found = [f for f in os.listdir(desktop_path) if f.lower().endswith('.zip')]
    
    if not zip_files_found:
        print("No zip files found on Desktop.")
        return

    print(f"Found {len(zip_files_found)} zip files. Starting extraction...")

    for zip_name in zip_files_found:
        zip_path = os.path.join(desktop_path, zip_name)
        try:
            print(f"--> Initial Extract: {zip_name}")
            with zipfile.ZipFile(zip_path, 'r') as zip_ref:
                zip_ref.extractall(temp_work_folder)
        except Exception as e:
            print(f"Error extracting {zip_name}: {e}")

    # 3. Recursive Extraction (The "Zip inside Zip" Fix)
    # We keep looking for zips in the temp folder until none are left
    print("Checking for nested zip files (zips inside zips)...")
    while True:
        nested_zips = []
        # Walk through temp folder to find any new zip files
        for root, dirs, files in os.walk(temp_work_folder):
            for file in files:
                if file.lower().endswith('.zip'):
                    nested_zips.append(os.path.join(root, file))
        
        if not nested_zips:
            break # No more zips found, we are done extracting

        for zip_path in nested_zips:
            try:
                # Extract in the same folder where the zip is
                extract_path = os.path.dirname(zip_path) 
                with zipfile.ZipFile(zip_path, 'r') as zip_ref:
                    zip_ref.extractall(extract_path)
                # Delete the inner zip so we don't process it again
                os.remove(zip_path)
            except Exception as e:
                print(f"Skipping corrupt nested zip: {zip_path}")

    # 4. Gather Video Files
    print("Extraction complete. Moving video files to Final Folder...")
    count = 0
    for root, dirs, files in os.walk(temp_work_folder):
        for file in files:
            if file.lower().endswith(video_extensions):
                src_path = os.path.join(root, file)
                dst_path = os.path.join(final_output_folder, file)

                # Handle duplicate filenames (e.g. two episodes named "S04E01.mkv")
                if os.path.exists(dst_path):
                    base, ext = os.path.splitext(file)
                    dst_path = os.path.join(final_output_folder, f"{base}_copy_{count}{ext}")
                
                shutil.move(src_path, dst_path)
                count += 1
                print(f"Moved: {file}")

    # 5. Cleanup
    print("Cleaning up temporary files...")
    shutil.rmtree(temp_work_folder)
    
    print("------------------------------------------------")
    print(f"SUCCESS! {count} video files moved to folder:")
    print(f"{final_output_folder}")

if __name__ == "__main__":
    main()