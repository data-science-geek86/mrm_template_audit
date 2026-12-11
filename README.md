![MRM Documentation Audit Banner](mrm_audit_thumbnail.svg)

# MRM Documentation Audit

The package is designed to audit the compliance of the development/validation documentation with prescribed standard templates (development or validation). 
Acceptable file format is MS Word file. It generates a well-formatted PDF document summarizing the results of an automated Model Risk Management (MRM) document audit.

---

## 📋 Table of Contents
1. [Overview](#overview)
2. [Usage Example](#usage-example)
3. [Dependencies](#dependencies)
4. [Function Signature](#function-signature)
5. [Input Data Structure](#input-data-structure)
6. [Report Architecture](#report-architecture) 

---

## Overview

This function converts structured output dictionary data from an XML/WordprocessingML document audit into a ReportLab PDF document.

### Features
* **Standardized Report Header:** Dynamic generation date, audit ID, and file references.
* **Executive Summary:** High-level audit status (`COMPLIANT` vs `ATTENTION REQUIRED`).
* **Internal Integrity (TOC Sync):** Tabulated comparison of Table of Contents vs. actual body headings.
* **Template Compliance & Structure:** Categorized analysis for missing mandatory sections, incorrect section numbering, and extra non-standard sections.
* **Audit Disclaimers:** Standard governance disclaimer included on a dedicated final page.

---

## Usage Example

```python
from mrm_template_audit.audit_mrm_doc import audit_model_document
from mrm_template_audit.generate_audit_pdf_report import generate_audit_pdf_report

# --- 1. Define your file paths ---
# (Here, we assume the template file and model document is stored under test folder)
MODEL_DOC = './test/MDD_Submission_v2 - TOC.docx'
TEMPLATE_DOC = './test/2_MDD_Template_TOC_NoManual_Section_Number.docx'

# --- 2. Execution Example ---
audit_output = audit_model_document(MODEL_DOC, TEMPLATE_DOC)

# --- 3. Generate the report ---
generate_audit_pdf_report(
    audit_results=audit_output,
    output_filename="./test/IFRS9_Audit_Report_2026.pdf"
)


```

---

## Dependencies

### Python Libraries
* `reportlab` (`SimpleDocTemplate`, `Paragraph`, `Table`, `TableStyle`, `Spacer`, `PageBreak`, `colors`, `inch`, `LETTER`)
* `datetime` (`datetime`)
* `os` (`os.path.abspath`)

---

## Function Signature 

### A) audit_model_document

```python
def audit_model_document(model_path, template_path):
    """
    Performs a comprehensive audit of a model document against a standard template.
    
    Includes bidirectional checks for missing mandatory sections (template vs model)
    and extra non-standard sections (model vs template).
	
	Args:
        model_path (str): Path of the model development/validation documenation file (MS Word file format) including file name.
        template_path (str): Path of the model development/validation template (MS Word file format) including file name.
    """
```

### B) generate_audit_pdf_report

```python
def generate_audit_pdf_report(audit_results: dict, output_filename: str) -> None

    """
    Generates a professional PDF report explaining audit findings.
    
    This function structures findings (internal discrepancies, template compliance gaps, 
    and successful alignments) into a branded PDF format with corporate styling.

    Args:
        audit_results (dict): The dictionary output from audit_model_document.
        output_filename (str): The desired path/filename for the generated PDF.
    """
```

## Input Data Structure
The audit_results comes from output of the function `audit_model_document` that has following schema:
You can run first the function `audit_model_document` and then `generate_audit_pdf_report` to generate the audit report as shown in the above example.

```

{'internal_discrepancies': [],
 'template_discrepancies': [{'issue': 'Incorrect Section Numbering',
   'section': 'model methodology',
   'details': "Expected numbering '3' as per template, but found '1' in model document."},
  {'issue': 'Incorrect Section Numbering',
   'section': 'variable selection',
   'details': "Expected numbering '3.1' as per template, but found '1.1' in model document."},
  {'issue': 'Extra/Non-Standard Section Detected',
   'section': 'development testing & performance',
   'details': "Heading Section 'development testing & performance' (Heading Number: 2) is not defined in the standard template."}],
 'doc_literal_toc': [{'type': 'Literal TOC Entry',
   'level': '2',
   'heading_number': '1',
   'heading_text': 'Model Methodology'},
  {'type': 'Literal TOC Entry',
   'level': '3',
   'heading_number': '1.1',
   'heading_text': 'Variable Selection'},
  {'type': 'Literal TOC Entry',
   'level': '2',
   'heading_number': '2',
   'heading_text': 'Development Testing & Performance'}],
 'template_structure': [{'type': 'Literal TOC Entry',
   'level': '1',
   'heading_number': '3',...}]
...
 'summary': {'total_toc_entries': 3,
  'total_body_headings': 3,
  'template_sections': 2},
 'template_file_name': 'f:\\E-Drive-Backup\\DataScienceTree\\A0_Analytics_Support\\Automation\\02_Deterministic_Reviewer\\mrm_template_audit_repo\\test\\2_MDD_Template_TOC_NoManual_Section_Number.docx',
 'audited_file_name': 'f:\\E-Drive-Backup\\DataScienceTree\\A0_Analytics_Support\\Automation\\02_Deterministic_Reviewer\\mrm_template_audit_repo\\test\\MDD_Submission_v2 - TOC.docx'}


```

## Report Architecture

```

┌───────────────────────────────────────────────┐
│              DOCUMENT AUDIT REPORT            │
│                                               |
|  Model: <Name>  |  Template: <Name>           │
│  Audit ID, Date & Reference Table             │
├───────────────────────────────────────────────┤
│  1. EXECUTIVE SUMMARY                         │
│     - Overall Audit Status (Pass/Fail)        │
│     - High-level Summary Metrics              │
├───────────────────────────────────────────────┤
│  2. INTERNAL INTEGRITY (TOC SYNCHRONIZATION)  │
│     - Synchronization Pass/Fail Status        │
│     - Technical Details Discrepancy Table     │
├───────────────────────────────────────────────┤
│  3. TEMPLATE COMPLIANCE & STRUCTURE           │
│     - A. Compliant Standard Sections          │
│     - B. Structural & Compliance Gaps Table   │
├───────────────────────────────────────────────┤
│  4. EXTRACTED DOCUMENT & TEMPLATE STRUCTURES  │
│     - A. Compliant Standard Sections          │
│     - B. Structural & Compliance Gaps Table   │
├───────────────────────────────────────────────┤
│  5. TEMPLATE VS. DOCUMENT STRUCTURAL VIEW     │
│     - A. Compliant Standard Sections          │
│     - B. Structural & Compliance Gaps Table   │
├───────────────────────────────────────────────┤
│  [PAGE BREAK]                                 │
│  Audit Notes & Disclaimers                    │
└───────────────────────────────────────────────┘

```

