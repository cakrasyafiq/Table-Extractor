import os
import argparse
import glob
from extractor import NutritionalTableExtractor

def get_image_files(input_path):
    valid_exts = ['.png', '.jpg', '.jpeg']
    if os.path.isfile(input_path):
        return [input_path]
    elif os.path.isdir(input_path):
        files = []
        for ext in valid_exts:
            files.extend(glob.glob(os.path.join(input_path, f"*{ext}")))
            files.extend(glob.glob(os.path.join(input_path, f"*{ext.upper()}")))
        return list(set(files))
    return []

def main():
    parser = argparse.ArgumentParser(description="Extract nutritional tables from images to CSV")
    parser.add_argument("--input", "-i", type=str, required=True, help="Input image file or directory")
    parser.add_argument("--output", "-o", type=str, required=True, help="Output directory for CSV files")
    
    args = parser.parse_args()
    
    input_files = get_image_files(args.input)
    if not input_files:
        print(f"No image files found at {args.input}")
        return
        
    print(f"Found {len(input_files)} image(s). Initializing extractor...")
    extractor = NutritionalTableExtractor()
    
    os.makedirs(args.output, exist_ok=True)
    
    for img_path in input_files:
        print(f"Processing: {img_path}")
        try:
            dfs = extractor.extract_from_image(img_path)
            if not dfs:
                print(f"  No tables found in {img_path}")
                continue
                
            base_name = os.path.splitext(os.path.basename(img_path))[0]
            for idx, df in enumerate(dfs):
                suffix = f"_{idx}" if len(dfs) > 1 else ""
                csv_path = os.path.join(args.output, f"{base_name}{suffix}.csv")
                extractor.save_to_csv(df, csv_path)
                print(f"  Saved to: {csv_path}")
                
        except Exception as e:
            print(f"  Error processing {img_path}: {e}")
            import traceback
            traceback.print_exc()

if __name__ == "__main__":
    main()
