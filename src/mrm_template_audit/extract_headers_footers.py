import pandas as pd
from docx import Document

def extract_headers_footers(docx_path, extract_type='both'):
    """
    Extracts headers and footers from a Word document into pandas DataFrames.
    
    Parameters:
    - docx_path (str): Path to the .docx file.
    - extract_type (str): 'header', 'footer', or 'both' (default).
    
    Returns:
    - Depending on `extract_type`:
      - 'header': DataFrame of headers
      - 'footer': DataFrame of footers
      - 'both': Tuple (df_headers, df_footers)
    """
    doc = Document(docx_path)
    
    header_data = []
    footer_data = []

    # Valid parameter options
    extract_type = extract_type.lower()
    if extract_type not in ['header', 'footer', 'both']:
        raise ValueError("extract_type must be 'header', 'footer', or 'both'")

    # Process headers if requested
    if extract_type in ['header', 'both']:
        for i, section in enumerate(doc.sections, start=1):
            header = section.header
            text = "\n".join([p.text.strip() for p in header.paragraphs if p.text.strip()])
            if text:
                header_data.append({"Section": i, "Header_Text": text})

    # Process footers if requested
    if extract_type in ['footer', 'both']:
        for i, section in enumerate(doc.sections, start=1):
            footer = section.footer
            text = "\n".join([p.text.strip() for p in footer.paragraphs if p.text.strip()])
            if text:
                footer_data.append({"Section": i, "Footer_Text": text})

    df_headers = pd.DataFrame(header_data)
    df_footers = pd.DataFrame(footer_data)

    if extract_type == 'header':
        return df_headers
    elif extract_type == 'footer':
        return df_footers
    else:
        return df_headers, df_footers

