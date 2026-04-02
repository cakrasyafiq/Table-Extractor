import os
import cv2
import pandas as pd
import io
import re
from paddleocr import PPStructureV3
from config import Config

class NutritionalTableExtractor:
    def __init__(self):
        # Initialize PPStructure
        # Depending on paddleocr version, layout=False might not be a direct keyword arg,
        # but PPStructure can take it. We will use the common args.
        kwargs = {
            'show_log': Config.SHOW_LOG,
            'lang': Config.OCR_LANG
        }
        if not Config.LAYOUT:
            # According to docs, to do table structure only without layout analysis:
            # We must set layout=False. 
            kwargs['layout'] = False
            
        self.table_engine = PPStructureV3(**kwargs)
        
    def extract_from_image(self, image_path):
        if not os.path.exists(image_path):
            raise FileNotFoundError(f"Image not found at {image_path}")
            
        img = cv2.imread(image_path)
        if img is None:
            raise ValueError(f"Could not read image at {image_path}")
            
        # Run table recognition
        result = self.table_engine(img)
        
        extracted_dfs = []
        for res in result:
            if res['type'] == 'table':
                html_string = res['res']['html']
                
                # Try to parse the HTML string to a pandas DataFrame
                try:
                    dfs = pd.read_html(io.StringIO(html_string))
                    if dfs:
                        df = dfs[0]
                        df_cleaned = self.normalize_nutrition_data(df)
                        extracted_dfs.append(df_cleaned)
                except ValueError as e:
                    # In case pandas fails to find tables
                    print(f"Pandas read_html error on table found: {e}")
                    
        return extracted_dfs
        
    def normalize_nutrition_data(self, df):
        """Clean the extracted DataFrame"""
        # Drop completely empty rows and columns
        df = df.dropna(how='all', axis=0)
        df = df.dropna(how='all', axis=1)
        
        # Let's clean up some OCR noise 
        def clean_cell(cell):
            if pd.isna(cell):
                return cell
            # Convert to string and strip
            text = str(cell).strip()
            # Replace some common HTML/OCR weirdness if needed
            return text
            
        # Apply element-wise cleaning
        for col in df.columns:
            df[col] = df[col].apply(clean_cell)
            
        return df
        
    def save_to_csv(self, df, output_path):
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        # Avoid pandas index
        # We output it with headers just as pandas extracts it
        df.to_csv(output_path, index=False, encoding='utf-8')
