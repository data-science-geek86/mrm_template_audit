import os
import pandas as pd
import re
import docx

# CODE CHANGE LOG:
## 11 DEC 2026 - Consistent output - Numbering regex pattern updated. This included numbering with textual bullets like Appendix 1 in numbering formats.
def extract_toc_from_document(file_path):
    """
    Extracts Table of Contents (TOC) entries from a Word document based on paragraph styles.
    
    This function parses the internal XML structure of a .docx file to identify 
    paragraphs styled with 'TOC' variants. It strips out tab characters and page 
    numbers commonly found in Word's generated TOC, then uses regular expressions 
    to separate the heading number from the heading text.

    Args:
        file_path (str): The system path to the .docx file to be processed.

    Returns:
        list[dict]: A list of dictionaries, where each dictionary represents a TOC entry:
            - type (str): Literal description of the entry type ("Literal TOC Entry").
            - level (str): The hierarchical level extracted from the style name (e.g., "1").
            - heading_number (str): The numeric prefix (e.g., "1.1"). Returns "N/A" if not found.
            - heading_text (str): The descriptive title of the section.
            
    Example:
        >>> extract_toc_from_document("report.docx")
        [{'type': 'Literal TOC Entry', 'level': '1', 'heading_number': '1.0', 'heading_text': 'Introduction'}]
    """

    # Load the document
    doc = docx.Document(file_path)
    body_elements = doc._body._body

    # 1. Extract Paragraphs with styles
    ps = body_elements.xpath('.//w:p')
    not_none = [p for p in ps if p.style]
    
    # 2. Filter for TOC styles and remove empty strings
    # We use a list of dictionaries to store the separate components
    toc_data = []

    # Regex pattern to separate Numbering (e.g., 1.2.3) from Title
    # Group 1: The Numbering | Group 2: The Title
    #heading_split_pattern = r'^([\d\.]+)\s+(.*)'
    
    #heading_split_pattern = r'^(?:Section\s+)?(\d+(?:\.\d+)*)\.?\s+(.*)'

    for p in not_none:
        style_name = p.style.lower()
        if style_name.startswith('toc'):
            # Get the level from the style name (e.g., 'toc 1' -> 1)
            level_match = re.search(r'\d+', style_name)
            level = level_match.group() if level_match else "Unknown"
            #print(style_name)
            
            # 1. Strip the Page Number (Everything after the LAST tab or large space)
            # We split by tab and keep everything EXCEPT the last element (the page number)
            parts = p.text.split('\t')
            if len(parts) > 1:
                # Rejoin everything except the last part in case titles have tabs
                raw_text = " ".join(parts[:-1]).strip()
            else:
                raw_text = p.text.strip()

            # 2. Robust Regex to separate Numbering from Heading Text
            # Pattern Explanation:
            # ^([\d\.]+)  -> Capture leading digits and dots (Group 1)
            # \.?         -> Optional trailing dot after the number (e.g., '3.')
            # [\s\t]+     -> One or more spaces OR tabs (The separator)
            # (.*)        -> The rest of the text (Group 2)
            #heading_split_pattern = r'^([\d\.]+)\.?[\s\t]+(.*)'
            udf_patterns = ["Archived", "Appendix", "Annex", "Exhibit", "Schedule"] 
            udf_pattern_string = "|".join(re.escape(pattern) for pattern in udf_patterns)

            # heading_split_pattern = re.compile(
            #     rf"^(?:Section\s+)?(\d+(?:\.\d+)*|(?:{udf_pattern_string})(?:\s+[A-Z0-9]+)?)"
            #     r"\.?\s*[:\-–]?\s+(.*)$",
            #     re.IGNORECASE,
            # )

            heading_split_pattern = re.compile(
                rf"^(?:Section\s+)?(\d+(?:\.\d+)*\.?|(?:{udf_pattern_string})(?:\s+[A-Z0-9]+)?\.?)"
                r"\s*[:\-–]?\s+(.*)$",
                re.IGNORECASE,
                )
            if raw_text:
                match = re.match(heading_split_pattern, raw_text)
                if match:
                    h_number = match.group(1)
                    h_text = match.group(2).strip()
                else:
                    # Fallback for non-numbered entries (e.g., "Executive Summary")
                    h_number = "N/A"
                    h_text = raw_text

                toc_data.append({
                    "type": "Literal TOC Entry",
                    "level": level,
                    "heading_number": h_number,
                    "heading_text": h_text
                })
    
    return(toc_data)

  
    
    


# CODE CHANGE LOG:
## 28 NOV 2027 - Consistent output - return statement is updated to align the output with `extract_heading_structure_with_numbering` 

from docx import Document
import re

def infer_toc_from_document(file_path):
    """
    Infers the Table of Contents (TOC) by analyzing the document's heading hierarchy.

    This function iterates through all paragraphs in a Word document to identify those 
    assigned a 'Heading' style. It extracts the structural level from the style name 
    and uses regular expressions to parse the section numbering and title text from 
    the paragraph content.

    Logic Details:
        - **Style Detection:** Filters paragraphs where the style name starts with 'Heading'.
        - **Level Extraction:** Extracts the digit from the style name (e.g., 'Heading 2' -> level 2).
        - **Numbering Regex:** Specifically handles standard numeric numbering (1.1, 1.2.3) 
          and 'Section' prefixes (e.g., 'Section 1.1 Introduction').
        - **Fallback:** If no numeric prefix is detected, the `heading_number` is set to 'N/A'.

    Args:
        file_path (str): The full path to the .docx file to be analyzed.

    Returns:
        list[dict]: A list of dictionaries representing the inferred structure. 
            Each dictionary contains:
            - **type** (str): The source of the inference ('Document Structure').
            - **level** (str): The hierarchical level of the heading.
            - **heading_number** (str): The extracted section number or 'N/A'.
            - **heading_text** (str): The descriptive title of the heading.

    Example:
        >>> entries = infer_toc_from_document("technical_spec.docx")
        >>> print(entries[0])
        {'type': 'Document Structure', 'level': '1', 'heading_number': '1', 'heading_text': 'Introduction'}
    """
    doc = Document(file_path)
    toc_entries = []
    
    print(f"--- Inferring TOC from Document Structure from: {file_path} ---")
    for para in doc.paragraphs:        
        # 2. Detect Heading Styles (The 'Structure' of the TOC)
        if para.style.name.startswith('Heading'):

            # style_name = para.style.name.lower()
            style_name = para.style.name
            level_match = re.search(r'\d+', style_name)
            level = level_match.group() if level_match else "Unknown"
            
            # Clean the text: Remove tab characters and page numbers
            # Word TOCs usually look like: "1.1 Section Title\t15"
            raw_text = para.text.split('\t')[0].strip()

            # Regex pattern to separate Numbering (e.g., 1.2.3) from Title
            # Group 1: The Numbering | Group 2: The Title
            heading_split_pattern = r'^(?:Section\s+)?(\d+(?:\.\d+)*)\.?\s+(.*)'
            
            # Separate Numbering from Text
            match = re.match(heading_split_pattern, raw_text)
            #print(match)
            if match:
                h_number = match.group(1)
                h_text = match.group(2)
            else:
                # Fallback if no numbering is found (e.g., Executive Summary)
                h_number = "N/A"
                h_text = raw_text
        
            toc_entries.append({
                "type": "Document Structure",
                "heading_number": h_number,
                "heading_text": h_text,
                "style": style_name,
                "level": level,
                })
            
    if toc_entries:
        print(f"--- Success - Inferred TOC from Document Structure from: {file_path} ---")
    else:
        print(f"--- Warning - Check the file manually. Unable to infer the TOC from Document Structure from: {file_path} ---")

    return toc_entries




###############################################################################################
import pandas as pd
from docx import Document
from docx.oxml.ns import qn

# DOCSTRING WIP - get_numbering_definitions 
    """
    Parses the internal `numbering.xml` of a Word document to extract list start values.

    This function navigates the Word document's XML hierarchy to map specific list 
    instances (`numId`) to their underlying abstract definitions. It identifies the 
    starting integer for every indentation level (ilvl), allowing the parser to 
    respect custom numbering (e.g., a document starting at Section 3 instead of 1).

    Args:
        doc (docx.document.Document): An initialized python-docx Document object.

    Returns:
        dict: A nested dictionary mapping list IDs to level start values.
            Format: `{ numId: { ilvl: start_value } }`
            Example: `{ '1': { 0: 3, 1: 1 } }` indicates a list where the top 
            level starts at 3.

    Note:
        Word stores numbering in two parts: `abstractNum` (the template) and 
        `num` (the instance). This function resolves the link between both.
    """

def get_numbering_definitions(doc):
    """
    Return numbering definitions by numId and level, including the level's
    start value, format, and display template.
    """
    try:
        numbering_xml = doc.part.numbering_part.element
    except (AttributeError, KeyError):
        return {}

    def read_level(level, fallback=None):
        fallback = fallback or {}
        start = level.find(qn("w:start"))
        num_fmt = level.find(qn("w:numFmt"))
        level_text = level.find(qn("w:lvlText"))

        return {
            "start": int(start.get(qn("w:val")))
            if start is not None
            else fallback.get("start", 1),
            "numFmt": num_fmt.get(qn("w:val"))
            if num_fmt is not None
            else fallback.get("numFmt", "decimal"),
            "lvlText": level_text.get(qn("w:val"))
            if level_text is not None
            else fallback.get("lvlText"),
        }

    abstract_levels = {}
    for abstract_num in numbering_xml.findall(qn("w:abstractNum")):
        abstract_id = abstract_num.get(qn("w:abstractNumId"))
        levels = {}

        for level in abstract_num.findall(qn("w:lvl")):
            ilvl = level.get(qn("w:ilvl"))
            if ilvl is not None:
                levels[int(ilvl)] = read_level(level)

        abstract_levels[abstract_id] = levels

    definitions = {}
    for num in numbering_xml.findall(qn("w:num")):
        num_id = num.get(qn("w:numId"))
        abstract_ref = num.find(qn("w:abstractNumId"))
        if abstract_ref is None:
            continue

        abstract_id = abstract_ref.get(qn("w:val"))
        if abstract_id not in abstract_levels:
            continue

        levels = {
            ilvl: level.copy()
            for ilvl, level in abstract_levels[abstract_id].items()
        }

        for override in num.findall(qn("w:lvlOverride")):
            ilvl_value = override.get(qn("w:ilvl"))
            if ilvl_value is None:
                continue

            ilvl = int(ilvl_value)
            level_override = override.find(qn("w:lvl"))
            if level_override is not None:
                levels[ilvl] = read_level(
                    level_override, levels.get(ilvl, {})
                )

            start_override = override.find(qn("w:startOverride"))
            if start_override is not None:
                levels.setdefault(
                    ilvl,
                    {"start": 1, "numFmt": "decimal", "lvlText": None},
                )
                levels[ilvl]["start"] = int(
                    start_override.get(qn("w:val"))
                )

        definitions[num_id] = levels

    return definitions


###############################################################################################


# DOCSTRING WIP - get_numbering_info(para):
    """
    Extracts numbering metadata (level and list ID) for a specific paragraph.

    The function checks for numbering properties (`numPr`) in two locations:
    1. Directly applied to the paragraph (Direct Formatting).
    2. Defined within the paragraph's associated Style (Style Formatting).

    Args:
        para (docx.text.paragraph.Paragraph): The paragraph object to inspect.

    Returns:
        tuple: A tuple containing (ilvl, numId):
            - ilvl (int): The indentation level (0 for top-level, 1 for sub-level, etc.).
            - numId (str): The unique identifier for the list instance.
            Returns (None, None) if the paragraph is not part of a list.

    Example:
        >>> level, list_id = get_numbering_info(paragraph)
        >>> print(level)
        0
    """

def get_numbering_info(para):
    """Return the paragraph's (ilvl, numId), including style numbering."""
    def read_num_pr(properties):
        if properties is None:
            return None, None

        num_pr = properties.find(qn("w:numPr"))
        if num_pr is None:
            return None, None

        ilvl_elem = num_pr.find(qn("w:ilvl"))
        num_id_elem = num_pr.find(qn("w:numId"))

        ilvl = (
            int(ilvl_elem.get(qn("w:val")))
            if ilvl_elem is not None
            else None
        )
        num_id = (
            num_id_elem.get(qn("w:val"))
            if num_id_elem is not None
            else None
        )
        return ilvl, num_id

    paragraph_properties = para._p.find(qn("w:pPr"))
    ilvl, num_id = read_num_pr(paragraph_properties)

    if num_id == "0":
        return None, None

    styles_root = para.part.styles.element
    style_id = para.style.style_id
    visited_style_ids = set()

    while style_id and style_id not in visited_style_ids:
        visited_style_ids.add(style_id)

        style_element = next(
            (
                style
                for style in styles_root.findall(qn("w:style"))
                if style.get(qn("w:styleId")) == style_id
            ),
            None,
        )
        if style_element is None:
            break

        style_properties = style_element.find(qn("w:pPr"))
        style_ilvl, style_num_id = read_num_pr(style_properties)

        if num_id is None:
            num_id = style_num_id
        if ilvl is None:
            ilvl = style_ilvl
        if num_id == "0":
            return None, None

        based_on = style_element.find(qn("w:basedOn"))
        style_id = (
            based_on.get(qn("w:val"))
            if based_on is not None
            else None
        )

    if num_id is None:
        return None, None

    return (ilvl if ilvl is not None else 0), num_id


def format_counter(value, number_format):
    """Format a counter using common Word numbering formats."""
    if number_format == "none":
        return ""

    if number_format == "decimalZero":
        return f"{value:02d}"

    if number_format in ("upperRoman", "lowerRoman") and value > 0:
        roman_values = (
            (1000, "M"), (900, "CM"), (500, "D"), (400, "CD"),
            (100, "C"), (90, "XC"), (50, "L"), (40, "XL"),
            (10, "X"), (9, "IX"), (5, "V"), (4, "IV"), (1, "I"),
        )
        remaining = value
        result = ""

        for amount, numeral in roman_values:
            count, remaining = divmod(remaining, amount)
            result += numeral * count

        return result if number_format == "upperRoman" else result.lower()

    if number_format in ("upperLetter", "lowerLetter") and value > 0:
        remaining = value
        result = ""

        while remaining:
            remaining -= 1
            result = chr(ord("A") + remaining % 26) + result
            remaining //= 26

        return result if number_format == "upperLetter" else result.lower()

    return str(value)


###############################################################################################

# CODE CHANGE LOG:
## 28 NOV 2027 - Consistent output - return statement is updated to align the output with `extract_heading_structure_with_numbering` 


import pandas as pd
from docx import Document

# extract_heading_structure_with_numbering
    """
    Extracts the document heading hierarchy by resolving auto-generated Word numbering.

    This function iterates through the paragraphs of a document and identifies those 
    with 'Heading' styles. It uses a stateful counter mechanism to track section 
    numbers across different list instances (numId) and indentation levels (ilvl). 
    It respects custom starting values (e.g., Section 3) by referencing the 
    provided numbering definitions.

    Logic Flow:
        1. **Detection:** Identifies paragraphs where the style name starts with 'Heading'.
        2. **State Tracking:** Uses `active_counters` with a key of `(numId, ilvl)` to 
           support multiple independent lists within a single document.
        3. **Initialization:** If a level is encountered for the first time, it starts 
           at the value defined in `num_definitions`.
        4. **Resetting:** When a higher-level heading is found (e.g., Level 1), all 
           active sub-level counters (Level 2+) for that list are reset to their 
           defined start values.
        5. **Formatting:** Constructs a dot-separated string (e.g., "1.2.1") based 
           on the current state of parent counters.

    Args:
        file_path (str): Path to the .docx file to be processed.
        num_definitions (dict): Numbering metadata obtained from `get_numbering_definitions`.
            Expected format: `{ numId: { ilvl: start_value } }`.

    Returns:
        list[dict]: A list of dictionaries consistent with other extraction tools.
            Each dictionary contains:
            - **heading_number** (str): The resolved section number (e.g., "3.1.2") or "N/A".
            - **heading_text** (str): The text content of the heading.
            - **style** (str): The original Word style name (e.g., "Heading 1").
            - **ilvl** (int or None): The raw indentation level extracted from the XML.

    Example:
        >>> doc = Document("MDD.docx")
        >>> defs = get_numbering_definitions(doc)
        >>> structure = extract_heading_structure_with_numbering("MDD.docx", defs)
    """
def extract_heading_structure_with_numbering(file_path, num_definitions, doc_heading_style="Heading"):
    """Extract heading text and its resolved Word numbering."""
    doc = Document(file_path)
    toc_entries = []
    active_counters = {}

    for para in doc.paragraphs:
        
        # Changed on 02/12/2026
        #if not para.style.name.lower().startswith("heading"):
        #if not doc_heading_style.lower() in para.style.name.lower():
        if not para.style.name.lower().startswith(doc_heading_style.lower()):
            continue

        level_match = re.search(r"\d+", para.style.name)
        level = level_match.group() if level_match else "Unknown"
        ilvl, num_id = get_numbering_info(para)

        heading_num = "N/A"

        if ilvl is not None and num_id is not None:
            level_definitions = num_definitions.get(num_id, {})
            current_level = level_definitions.get(
                ilvl, {"start": 1, "numFmt": "decimal", "lvlText": None}
            )
            state_key = (num_id, ilvl)

            if state_key not in active_counters:
                active_counters[state_key] = current_level["start"]
            else:
                active_counters[state_key] += 1

            for child_level in range(ilvl + 1, 10):
                child_key = (num_id, child_level)
                if child_key in active_counters:
                    child_start = level_definitions.get(
                        child_level, {"start": 1}
                    )["start"]
                    active_counters[child_key] = child_start - 1

            level_text = current_level.get("lvlText")
            if level_text:
                def replace_level_number(match):
                    referenced_level = int(match.group(1)) - 1
                    referenced_definition = level_definitions.get(
                        referenced_level,
                        {"start": 1, "numFmt": "decimal"},
                    )
                    value = active_counters.get(
                        (num_id, referenced_level),
                        referenced_definition["start"],
                    )
                    return format_counter(
                        value, referenced_definition.get("numFmt", "decimal")
                    )

                heading_num = re.sub(
                    r"%([1-9])", replace_level_number, level_text
                )
            else:
                heading_num = ".".join(
                    str(active_counters.get((num_id, index), 1))
                    for index in range(ilvl + 1)
                )

        toc_entries.append({
            "type": "Document Structure",
            "heading_number": heading_num,
            "heading_text": para.text.strip(),
            "style": para.style.name,
            "level": level,
            "ilvl": ilvl,
        })

    return toc_entries

####################################################################################################


import os
import numpy as np
from docx import Document

def audit_model_document(model_path, template_path):
    """
    Performs a comprehensive audit of a model document against a standard template.
    
    Includes bidirectional checks for missing mandatory sections (template vs model)
    and extra non-standard sections (model vs template).
    """
    audit_report = {
        "internal_discrepancies": [],
        "template_discrepancies": []
    }

    # --- PART 1: Internal TOC vs Body Consistency ---
    literal_toc = extract_toc_from_document(model_path)
    filtered_literal_toc = [
        item for item in literal_toc 
        if not (
            item['type'] == 'Literal TOC Entry' and 
            item['level'] == 'Unknown' and 
            item['heading_number'] == 'N/A' and 
            'contents' in item['heading_text'].lower()
            )
    ]

    model_doc_obj = Document(model_path)
    model_num_defs = get_numbering_definitions(model_doc_obj)
    body_headings = extract_heading_structure_with_numbering(model_path, model_num_defs)
    filtered_body_headings = [
        item for item in body_headings 
        if not (
            item['heading_number'] == 'N/A' and 
            item['heading_text'].lower().strip()==''
            )
            
    ]

    for i, toc_entry in enumerate(filtered_literal_toc):
        try:
            body_match = filtered_body_headings[i]
            if (toc_entry['heading_number'] != body_match['heading_number'] or 
                toc_entry['heading_text'] != body_match['heading_text']):
                
                audit_report["internal_discrepancies"].append({
                    "issue": "TOC and Body Heading Mismatch",
                    "toc_location": f"Entry {i+1}",
                    "details": f"TOC says '{toc_entry['heading_number']} {toc_entry['heading_text']}' "
                               f"but Body contains '{body_match['heading_number']} {body_match['heading_text']}'"
                })
        except IndexError:
            audit_report["internal_discrepancies"].append({
                "issue": "Missing Body Heading",
                "details": f"TOC entry '{toc_entry['heading_text']}' has no corresponding heading in the body."
            })

    # --- PART 2: Model vs Template Compliance ---

##########################################################################################################
########### 28 NOV 2026 - TOC is not available in Template, read it from BODY of the Template ############
    template_structure = extract_toc_from_document(template_path)
    #print(template_structure)
    if not template_structure:
        template_structure = infer_toc_from_document(template_path)
        all_na = all(item.get('heading_number') == 'N/A' for item in template_structure)
        #print(all_na)  # Output: False

        if all_na:
            print(f"--- Warning - TOC in template does not seem to be in standard format or structure. Trying to infer the TOC from Document Structure from: {template_path} ---")
            template_doc_obj = Document(template_path)
            template_num_defs = get_numbering_definitions(template_doc_obj)
            template_structure = extract_heading_structure_with_numbering(template_path, template_num_defs)
            #print(template_structure)
        elif not all_na:
            template_structure = template_structure

        else:
            print(f"--- Warning - Check the file manually. Unable to infer the TOC from Document Structure from: {template_path} ---")
            return
        
##########################################################################################################
##########################################################################################################

    filtered_template_structure = [
        item for item in template_structure 
        if not (
            item['type'] == 'Literal TOC Entry' and 
            item['level'] == 'Unknown' and 
            item['heading_number'] == 'N/A' and 
            'contents' in item['heading_text'].lower()
        )
    ]

    # Create lookup maps (Text -> Number)
    template_map = {item['heading_text'].lower(): item['heading_number'] for item in filtered_template_structure}
    model_map = {item['heading_text'].lower(): item['heading_number'] for item in body_headings}

    # CHECK A: Template vs Model (Missing Mandatory or Incorrect Numbering)
    for t_text, t_num in template_map.items():
        if t_text not in model_map:
            audit_report["template_discrepancies"].append({
                "issue": "Missing Mandatory Section",
                "section": t_text,
                "details": f"Section '{t_text}' is required by template but missing in model document."
            })
        elif model_map[t_text] != t_num:
            audit_report["template_discrepancies"].append({
                "issue": "Incorrect Section Numbering",
                "section": t_text,
                "details": f"Expected numbering '{t_num}' as per template, but found '{model_map[t_text]}' in model document."
            })

    # CHECK B: Model vs Template (Extra/Non-Standard Sections)
    for m_text, m_num in model_map.items():
        if m_text not in template_map:
            audit_report["template_discrepancies"].append({
                "issue": "Extra/Non-Standard Section Detected",
                "section": m_text,
                "details": f"Heading Section '{m_text}' (Heading Number: {m_num}) is not defined in the standard template."
            })

    # Data Attachments for transparency
    audit_report["doc_literal_toc"] = filtered_literal_toc
    audit_report["template_structure"] = filtered_template_structure
    audit_report["body_headings"] = body_headings

    # ADDITIONAL INFORMATION: 
    doc_body_headings =  pd.DataFrame(audit_report['body_headings'])
    # Suffix the columns with "Document" to avoid confusion with template headings
    doc_body_headings.columns = [f"Document_{col}" for col in doc_body_headings.columns]

    template_structure = pd.DataFrame(audit_report['template_structure'])
    # Suffix the columns with "Template" to avoid confusion with document headings
    template_structure.columns = [f"Template_{col}" for col in template_structure.columns]

    # Merge doc_body_headings with template_structure on heading_text (case-insensitive) such that heading order from template is preserved, and any missing headings from either side are flagged
    
    doc_template_merged_df = pd.merge(
         
        template_structure,
        doc_body_headings, 
        right_on = doc_body_headings['Document_heading_text'].str.lower(), 
        left_on = template_structure['Template_heading_text'].str.lower(), 
        how='outer', 
        indicator=True
    )

    # Sort using a tuple of integers as the sort key
    # def parse_section_key(x):
    #     if pd.isna(x) or str(x).strip() == "":
    #         return (float("inf"),)  # Pushes NaN/empty rows to the end
    #     return tuple(int(part) for part in str(x).strip().replace("N/A", "").split(".") if part)

    # doc_template_merged_df_sorted = doc_template_merged_df.sort_values(
    #     by="Template_heading_number",
    #     key=lambda col: col.map(parse_section_key)
    #     ).reset_index(drop=True)

    # Sort each component numerically when possible, otherwise alphabetically.
    def parse_section_key(x):
        if pd.isna(x):
            return ((2, ""),)  # Missing values sort last

        value = str(x).strip()
        if not value or value.casefold() == "n/a":
            return ((2, ""),)

        return tuple(
            (0, int(part)) if part.isdigit() else (1, part.casefold())
            for part in value.split(".")
            if part.strip()
        )

    doc_template_merged_df_sorted = (
        doc_template_merged_df
        .sort_values(
            by="Template_heading_number",
            key=lambda col: col.map(parse_section_key),
        )
        .reset_index(drop=True)
    )


    # Rename columns (key_0, merge_indicator) to more meaningful names
    doc_template_merged_df_sorted.rename(columns={
        'key_0': 'heading_text',
        '_merge': 'match_indicator'
    }, inplace=True)

    # Rename values of match_indicator to more descriptive terms
    doc_template_merged_df_sorted['match_indicator'] = doc_template_merged_df_sorted['match_indicator'].map({
        'left_only': 'Template Only',
        'right_only': 'Document Only',
        'both': 'Matched in Both Template and Document'
    })
    #print(doc_template_merged_df_sorted.columns)

    
    # Rename columns to be more presentatable and descriptive
    doc_template_merged_df_sorted.rename(columns={
        'heading_text': 'Heading Text',
        'Template_type': 'Template Type',
        'Template_level': 'Template Level',
        'Template_heading_number': 'Template Heading Number',
        'Template_heading_text': 'Template Heading Text',
        'Document_type': 'Document Type',
        'Document_heading_number': 'Document Heading Number',
        'Document_heading_text': 'Document Heading Text',
        'Document_style': 'Document Style',
        'Document_ilvl': 'Document Level',
        'match_indicator': 'Match Indicator'
    }, inplace=True)


    # Rename "doc_template_merged_df" table be more descriptive or suggestive of its purpose    
    audit_report["doc_template_structural_view"] = doc_template_merged_df_sorted

    # Additional Info: 
    audit_report["summary"] = {
        "total_toc_entries": len(filtered_literal_toc),
        "total_body_headings": len(body_headings),
        "template_sections": len(filtered_template_structure)
    }

    audit_report["template_file_name"] = os.path.abspath(template_path)
    audit_report["audited_file_name"] = os.path.abspath(model_path)

    if not audit_report["internal_discrepancies"]:
        print("=== INTERNAL INTEGRITY AUDIT (TOC vs. Body) ===")
        print("No discrepancies found. TOC matches the Document Body.")
    if not audit_report["template_discrepancies"]:
        print("=== TEMPLATE COMPLIANCE AUDIT (Model vs. Standard) ===")
        print("Document is 100% compliant with the Enterprise Template.")

    return audit_report




