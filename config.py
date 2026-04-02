# Configuration options for the Nutritional Table OCR Extractor

class Config:
    # PaddleOCR PPStructure parameters
    OCR_LANG = 'en'  # Use English model for better Latin-script table parsing on Indonesian text
    SHOW_LOG = False
    LAYOUT = False   # Disable layout analysis since our images are often cropped directly to the table
    
    # Expected structured output columns (simplified)
    # The actual output might be wider depending on the input image
    DEFAULT_CSV_COLUMNS = [
        "Nutrient",
        "Amount",
        "AKG_Percentage"
    ]
