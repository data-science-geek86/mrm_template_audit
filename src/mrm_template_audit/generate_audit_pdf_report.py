import os
from datetime import datetime
from xml.sax.saxutils import escape

import pandas as pd
from reportlab.lib import colors
from reportlab.lib.pagesizes import LETTER
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import (
    LongTable,
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

# Fallback palette & styles if not already defined in your module
COLOR_PRIMARY = globals().get("COLOR_PRIMARY", colors.HexColor("#1B365D"))
COLOR_SECONDARY = globals().get("COLOR_SECONDARY", colors.HexColor("#7F8C8D"))
COLOR_TEXT = globals().get("COLOR_TEXT", colors.HexColor("#1F2933"))
COLOR_PASS = globals().get("COLOR_PASS", colors.HexColor("#1E7E34"))
COLOR_FAIL = globals().get("COLOR_FAIL", colors.HexColor("#B02A37"))
COLOR_WARNING = globals().get("COLOR_WARNING", colors.HexColor("#B45309"))


def _esc(val) -> str:
    """Safely convert any value (including None/NaN) to XML-escaped string for ReportLab."""
    if val is None or (isinstance(val, float) and pd.isna(val)):
        return "-"
    return escape(str(val))


def _ensure_corporate_styles():
    """Return existing corporate styles if available, otherwise build defaults."""

    base = getSampleStyleSheet()

    if "get_corporate_styles" in globals() and callable(globals()["get_corporate_styles"]):
        styles = globals()["get_corporate_styles"]()
    else:
        styles = base

    required_styles = {
            "CorporateTitle": ParagraphStyle(
                "CorporateTitle",
                parent=base["Heading1"],
                fontSize=20,
                leading=24,
                textColor=COLOR_PRIMARY,
                spaceAfter=6,
            ),
            "CorporateSubtitle": ParagraphStyle(
                "CorporateSubtitle",
                parent=base["Normal"],
                fontSize=10,
                leading=14,
                textColor=COLOR_SECONDARY,
                spaceAfter=14,
            ),
            "SectionHeader": ParagraphStyle(
                "SectionHeader",
                parent=base["Heading2"],
                fontSize=13,
                leading=17,
                textColor=COLOR_PRIMARY,
                spaceBefore=8,
                spaceAfter=6,
            ),
            "SubSectionHeader": ParagraphStyle(
                "SubSectionHeader",
                parent=base["Heading3"],
                fontSize=11,
                leading=14,
                textColor=COLOR_TEXT,
                spaceBefore=6,
                spaceAfter=4,
            ),
            "CorporateBody": ParagraphStyle(
                "CorporateBody",
                parent=base["Normal"],
                fontSize=9.5,
                leading=13,
                textColor=COLOR_TEXT,
            ),
            "CellSmall": ParagraphStyle(
                "CellSmall",
                parent=base["Normal"],
                fontSize=8,
                leading=10.5,
                textColor=COLOR_TEXT,
            ),
            "StatusPass": ParagraphStyle(
                "StatusPass",
                parent=base["Normal"],
                fontSize=9.5,
                leading=13,
                textColor=COLOR_PASS,
            ),
            "StatusFail": ParagraphStyle(
                "StatusFail",
                parent=base["Normal"],
                fontSize=9.5,
                leading=13,
                textColor=COLOR_FAIL,
            ),
        }

    # Support both ReportLab StyleSheet1 (uses .byName / .add) and plain dict
    existing_names = styles.byName if hasattr(styles, "byName") else styles
    for name, style_obj in required_styles.items():
        if name not in existing_names:
            if hasattr(styles, "add"):
                styles.add(style_obj)
            else:
                styles[name] = style_obj

    return styles


def _standard_table_style(header_bg=colors.HexColor("#D9E6F2"), header_fg=COLOR_TEXT):
    return TableStyle([
        ("GRID", (0, 0), (-1, -1), 0.5, COLOR_SECONDARY),
        ("BACKGROUND", (0, 0), (-1, 0), header_bg),
        ("TEXTCOLOR", (0, 0), (-1, 0), header_fg),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, 0), 9),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("LEFTPADDING", (0, 0), (-1, -1), 5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 5),
    ])


def generate_audit_pdf_report(audit_results: dict, output_filename: str) -> None:
    """
    Generate a structured PDF audit report covering executive summary, counts,
    internal/template discrepancies, extracted structures, and structural comparison.
    """
    doc = SimpleDocTemplate(
        output_filename,
        pagesize=LETTER,
        rightMargin=inch,
        leftMargin=inch,
        topMargin=inch,
        bottomMargin=inch,
    )
    styles = _ensure_corporate_styles()
    story = []
    now = datetime.now()
    generation_date = now.strftime("%Y-%m-%d %H:%M:%S")
    audit_id = f"AUDIT-{now.strftime('%Y%m%d-%H%M%S')}"

    model_filename = _esc(audit_results.get("audited_file_name", "Not Specified"))
    template_filename = _esc(audit_results.get("template_file_name", "Not Specified"))

    # =========================================================================
    # HEADER & METADATA
    # =========================================================================
    story.append(Paragraph("DOCUMENT AUDIT REPORT", styles["CorporateTitle"]))

    """     
    story.append(
        Paragraph(
            f"<b>Model:</b> {model_filename}<br/><b>Template:</b> {template_filename}",
            styles["CorporateSubtitle"],
        )
    ) 
    
    """

    ref_data = [
        [Paragraph("<b>Audit ID</b>", styles["CorporateBody"]), Paragraph(_esc(audit_id), styles["CorporateBody"])],
        [Paragraph("<b>Generated</b>", styles["CorporateBody"]), Paragraph(_esc(generation_date), styles["CorporateBody"])],
        [
            Paragraph("<b>Analysis Basis</b>", styles["CorporateBody"]),
            Paragraph("WordprocessingML Structure, Headings & Numbering Resolution", styles["CorporateBody"]),
        ],

        [
            Paragraph("<b>Template File</b>", styles["CorporateBody"]), 
            Paragraph(_esc(template_filename), styles["CorporateBody"])
        ],

        [
            Paragraph("<b>Audited Model File</b>", styles["CorporateBody"]), 
            Paragraph(_esc(model_filename), styles["CorporateBody"])
        ],

    ]
    ref_table = Table(ref_data, colWidths=[1.6 * inch, 4.9 * inch])
    ref_table.setStyle(
        TableStyle([
            ("GRID", (0, 0), (-1, -1), 0.5, COLOR_SECONDARY),
            ("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#F8F9F9")),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("PADDING", (0, 0), (-1, -1), 5),
        ])
    )
    story.append(ref_table)
    story.append(Spacer(1, 0.25 * inch))

    # =========================================================================
    # 1. EXECUTIVE SUMMARY & COUNTS
    # =========================================================================
    story.append(Paragraph("1. EXECUTIVE SUMMARY", styles["SectionHeader"]))

    internal_discrepancies = audit_results.get("internal_discrepancies") or []
    template_discrepancies = audit_results.get("template_discrepancies") or []
    summary_counts = audit_results.get("summary") or {}

    int_errs = len(internal_discrepancies)
    tpl_errs = len(template_discrepancies)
    total_issues = int_errs + tpl_errs

    if total_issues == 0:
        status_markup = f"<b><font color='{COLOR_PASS.hexval()}'>COMPLIANT</font></b>"
        summary_note = (
            "Zero internal or template discrepancies were detected. The document matches "
            "the expected structure and numbering."
        )
    else:
        status_markup = f"<b><font color='{COLOR_FAIL.hexval()}'>ATTENTION REQUIRED</font></b>"
        summary_note = (
            f"{total_issues} discrepancy item(s) detected ({int_errs} internal, "
            f"{tpl_errs} template). Review Sections 2–4 for full details."
        )

    story.append(Paragraph(f"<b>Overall Status:</b> {status_markup}", styles["CorporateBody"]))
    story.append(Paragraph(_esc(summary_note), styles["CorporateBody"]))
    story.append(Spacer(1, 0.12 * inch))

    counts_data = [
        ["Metric", "Value"],
        ["Total TOC Entries", _esc(summary_counts.get("total_toc_entries", len(audit_results.get("doc_literal_toc") or [])))],
        ["Total Body Headings", _esc(summary_counts.get("total_body_headings", len(audit_results.get("body_headings") or [])))],
        ["Template Sections", _esc(summary_counts.get("template_sections", len(audit_results.get("template_structure") or [])))],
        ["Internal Discrepancies", str(int_errs)],
        ["Template Discrepancies", str(tpl_errs)],
    ]
    counts_table = Table(counts_data, colWidths=[3.5 * inch, 3.0 * inch], repeatRows=1)
    counts_table.setStyle(_standard_table_style())
    story.append(counts_table)
    story.append(Spacer(1, 0.25 * inch))

    # =========================================================================
    # 2. INTERNAL INTEGRITY (TOC SYNCHRONIZATION)
    # =========================================================================
    story.append(Paragraph("2. INTERNAL INTEGRITY (TOC SYNCHRONIZATION)", styles["SectionHeader"]))

    if int_errs == 0:
        story.append(
            Paragraph("PASS: No internal TOC vs. body discrepancies were reported.", styles["StatusPass"])
        )
    else:
        story.append(
            Paragraph(f"{int_errs} internal discrepancy(ies) detected.", styles["StatusFail"])
        )
        story.append(Spacer(1, 0.08 * inch))
        int_rows = [[
            Paragraph("<b>#</b>", styles["CellSmall"]),
            Paragraph("<b>Issue</b>", styles["CellSmall"]),
            Paragraph("<b>TOC Location</b>", styles["CellSmall"]),
            Paragraph("<b>Details</b>", styles["CellSmall"]),
        ]]
        for idx, err in enumerate(internal_discrepancies, 1):
            int_rows.append([
                Paragraph(str(idx), styles["CellSmall"]),
                Paragraph(f"<b>{_esc(err.get('issue'))}</b>", styles["CellSmall"]),
                Paragraph(_esc(err.get("toc_location", "N/A")), styles["CellSmall"]),
                Paragraph(_esc(err.get("details")), styles["CellSmall"]),
            ])
        int_table = LongTable(int_rows, colWidths=[0.4 * inch, 1.6 * inch, 1.3 * inch, 3.2 * inch], repeatRows=1)
        int_table.setStyle(_standard_table_style())
        story.append(int_table)

    story.append(Spacer(1, 0.25 * inch))

    # =========================================================================
    # 3. TEMPLATE COMPLIANCE & STRUCTURE
    # =========================================================================
    story.append(Paragraph("3. TEMPLATE COMPLIANCE & STRUCTURE", styles["SectionHeader"]))

    template_structure = audit_results.get("template_structure") or []
    print(f"Template Structure: {template_structure}")
    
    missing = [e for e in template_discrepancies if "Missing Mandatory" in str(e.get("issue", ""))]
    numbering = [e for e in template_discrepancies if "Incorrect Section Numbering" in str(e.get("issue", ""))]
    extra = [e for e in template_discrepancies if "Extra/Non-Standard" in str(e.get("issue", ""))]
    matched_ids = {id(x) for x in (missing + numbering + extra)}
    other_tpl = [e for e in template_discrepancies if id(e) not in matched_ids]

    story.append(Paragraph("3A. Standard Template Sections Status", styles["SubSectionHeader"]))
    all_tpl_sections = {
        str(item.get("heading_text", "")).strip().lower()
        for item in template_structure
        if item.get("heading_text")
    }
    missing_texts = {str(e.get("section", "")).strip().lower() for e in missing}
    incorrect_num_texts = {str(e.get("section", "")).strip().lower() for e in numbering}
    #compliant_sections = sorted(all_tpl_sections - missing_texts - incorrect_num_texts)
    compliant_sections = all_tpl_sections - missing_texts - incorrect_num_texts
    print(f"Compliant Sections: {compliant_sections}")
    
    if compliant_sections:
        compliant_str = "  |  ".join(s.title() for s in compliant_sections)
        story.append(
            Paragraph(f"Compliant sections: <i>{_esc(compliant_str)}</i>", styles["StatusPass"])
        )
    else:
        total_tpl = len(all_tpl_sections)
        story.append(
            #Paragraph("No template sections passed without numbering or presence issues.", styles["CorporateBody"])
            Paragraph(f"""
            None of the {total_tpl} expected template sections passed without issues - each is affected by 
            missing content, numbering discrepancies, or both. See Section 3B for specific remediation items.
            """, styles["CorporateBody"])
                        
        )

    story.append(Spacer(1, 0.1 * inch))
    story.append(Paragraph("3B. Template Discrepancies", styles["SubSectionHeader"]))

    if tpl_errs == 0:
        story.append(Paragraph("PASS: No template discrepancies detected.", styles["StatusPass"]))
    else:
        gap_rows = [[
            Paragraph("<b>Category</b>", styles["CellSmall"]),
            Paragraph("<b>Section</b>", styles["CellSmall"]),
            Paragraph("<b>Details</b>", styles["CellSmall"]),
        ]]
        for m in missing:
            gap_rows.append([
                Paragraph(f"<b><font color='{COLOR_FAIL.hexval()}'>Missing Mandatory</font></b>", styles["CellSmall"]),
                Paragraph(_esc(m.get("section")), styles["CellSmall"]),
                Paragraph(_esc(m.get("details") or "Required by template but missing."), styles["CellSmall"]),
            ])
        for n in numbering:
            gap_rows.append([
                Paragraph(f"<b><font color='{COLOR_WARNING.hexval()}'>Incorrect Numbering</font></b>", styles["CellSmall"]),
                Paragraph(_esc(n.get("section")), styles["CellSmall"]),
                Paragraph(_esc(n.get("details")), styles["CellSmall"]),
            ])
        for ex in extra:
            gap_rows.append([
                Paragraph("<b>Extra Section</b>", styles["CellSmall"]),
                Paragraph(_esc(ex.get("section")), styles["CellSmall"]),
                Paragraph(_esc(ex.get("details") or "Not defined in standard template."), styles["CellSmall"]),
            ])
        for ot in other_tpl:
            gap_rows.append([
                Paragraph(f"<b>{_esc(ot.get('issue', 'Other'))}</b>", styles["CellSmall"]),
                Paragraph(_esc(ot.get("section")), styles["CellSmall"]),
                Paragraph(_esc(ot.get("details")), styles["CellSmall"]),
            ])

        gap_table = LongTable(gap_rows, colWidths=[1.5 * inch, 1.8 * inch, 3.2 * inch], repeatRows=1)
        #gap_table.setStyle(_standard_table_style(header_bg=COLOR_SECONDARY, header_fg=colors.white))
        gap_table.setStyle(_standard_table_style())
        story.append(gap_table)

    story.append(Spacer(1, 0.25 * inch))

    # =========================================================================
    # 4. EXTRACTED STRUCTURES (TOC, TEMPLATE, BODY HEADINGS)
    # =========================================================================
    story.append(Paragraph("4. EXTRACTED DOCUMENT & TEMPLATE STRUCTURES", styles["SectionHeader"]))

    # 4A. Document Literal TOC
    story.append(Paragraph("4A. Document Literal TOC", styles["SubSectionHeader"]))
    toc_entries = audit_results.get("doc_literal_toc") or []
    if toc_entries:
        toc_rows = [[
            Paragraph("<b>#</b>", styles["CellSmall"]),
            Paragraph("<b>Type</b>", styles["CellSmall"]),
            Paragraph("<b>Level</b>", styles["CellSmall"]),
            Paragraph("<b>Heading Number</b>", styles["CellSmall"]),
            Paragraph("<b>Heading Text</b>", styles["CellSmall"]),
        ]]
        for i, item in enumerate(toc_entries, 1):
            toc_rows.append([
                Paragraph(str(i), styles["CellSmall"]),
                Paragraph(_esc(item.get("type")), styles["CellSmall"]),
                Paragraph(_esc(item.get("level")), styles["CellSmall"]),
                Paragraph(_esc(item.get("heading_number")), styles["CellSmall"]),
                Paragraph(_esc(item.get("heading_text")), styles["CellSmall"]),
            ])
        story.append(LongTable(toc_rows, colWidths=[0.35 * inch, 1.25 * inch, 0.65 * inch, 0.85 * inch, 3.4 * inch], repeatRows=1))
        story[-1].setStyle(_standard_table_style())
    else:
        story.append(Paragraph("No literal TOC entries found.", styles["CorporateBody"]))

    story.append(Spacer(1, 0.15 * inch))

    # 4B. Template Structure
    story.append(Paragraph("4B. Template Structure", styles["SubSectionHeader"]))
    if template_structure:
        tpl_rows = [[
            Paragraph("<b>#</b>", styles["CellSmall"]),
            Paragraph("<b>Type</b>", styles["CellSmall"]),
            Paragraph("<b>Level</b>", styles["CellSmall"]),
            Paragraph("<b>Heading Number</b>", styles["CellSmall"]),
            Paragraph("<b>Heading Text</b>", styles["CellSmall"]),
        ]]
        for i, item in enumerate(template_structure, 1):
            tpl_rows.append([
                Paragraph(str(i), styles["CellSmall"]),
                Paragraph(_esc(item.get("type")), styles["CellSmall"]),
                Paragraph(_esc(item.get("level")), styles["CellSmall"]),
                Paragraph(_esc(item.get("heading_number")), styles["CellSmall"]),
                Paragraph(_esc(item.get("heading_text")), styles["CellSmall"]),
            ])
        story.append(LongTable(tpl_rows, colWidths=[0.35 * inch, 1.25 * inch, 0.65 * inch, 0.85 * inch, 3.4 * inch], repeatRows=1))
        story[-1].setStyle(_standard_table_style())
    else:
        story.append(Paragraph("No template structure entries found.", styles["CorporateBody"]))

    story.append(Spacer(1, 0.15 * inch))

    # 4C. Document Body Headings
    story.append(Paragraph("4C. Document Body Headings", styles["SubSectionHeader"]))
    body_headings = audit_results.get("body_headings") or []
    if body_headings:
        body_rows = [[
            Paragraph("<b>#</b>", styles["CellSmall"]),
            Paragraph("<b>Type</b>", styles["CellSmall"]),
            Paragraph("<b>Level</b>", styles["CellSmall"]),
            Paragraph("<b>Heading Number</b>", styles["CellSmall"]),
            Paragraph("<b>Heading Text</b>", styles["CellSmall"]),
            #Paragraph("<b>Style</b>", styles["CellSmall"]),
            #Paragraph("<b>ILVL</b>", styles["CellSmall"]),
        ]]
        for i, item in enumerate(body_headings, 1):
            body_rows.append([
                Paragraph(str(i), styles["CellSmall"]),
                Paragraph(_esc(item.get("type")), styles["CellSmall"]),
                Paragraph(_esc(item.get("level")), styles["CellSmall"]),
                Paragraph(_esc(item.get("heading_number")), styles["CellSmall"]),
                Paragraph(_esc(item.get("heading_text")), styles["CellSmall"]),
                #Paragraph(_esc(item.get("style")), styles["CellSmall"]),
                #Paragraph(_esc(item.get("ilvl")), styles["CellSmall"]),
            ])
        story.append(LongTable(body_rows, colWidths=[0.35 * inch, 1.25 * inch, 0.65 * inch, 0.85 * inch, 3.4 * inch], repeatRows=1))
        story[-1].setStyle(_standard_table_style())
    else:
        story.append(Paragraph("No body headings found.", styles["CorporateBody"]))

    story.append(Spacer(1, 0.25 * inch))

    # =========================================================================
    # 5. STRUCTURAL COMPARISON VIEW (DATAFRAME)
    # =========================================================================
    story.append(Paragraph("5. TEMPLATE VS. DOCUMENT STRUCTURAL VIEW", styles["SectionHeader"]))
    struct_df = audit_results.get("doc_template_structural_view")
    print(struct_df)
    if isinstance(struct_df, pd.DataFrame) and not struct_df.empty:
        # Select/order key columns cleanly if present, otherwise include all columns
        preferred_cols = [
            #"Heading Text",
            "Template Heading Number",
            "Template Heading Text",
            #"Template Level",
            "Document Heading Number",
            "Document Heading Text",
            #"Document Style",
            #"Document Level",
            #"Template Type",
            #"Document Type",
            "Match Indicator"
        ]

        #cols = [c for c in preferred_cols if c in struct_df.columns] + [
        #    c for c in struct_df.columns if c not in preferred_cols
        #]

        cols = preferred_cols

        df_rows = [[Paragraph(f"<b>{_esc(c)}</b>", styles["CellSmall"]) for c in cols]]
        for _, row in struct_df[cols].iterrows():
            df_rows.append([Paragraph(_esc(row[c]), styles["CellSmall"]) for c in cols])

        # Distribute 6.5 inches evenly across columns
        col_w = (6.5 * inch) / max(len(cols), 1)
        df_table = LongTable(df_rows, colWidths=[col_w] * len(cols), repeatRows=1)
        df_table.setStyle(_standard_table_style())
        story.append(df_table)
    else:
        story.append(Paragraph("No structural comparison table available.", styles["CorporateBody"]))

    # =========================================================================
    # DISCLAIMER PAGE
    # =========================================================================
    story.append(PageBreak())
    story.append(Spacer(1, 1.5 * inch))
    story.append(Paragraph("Audit Notes & Disclaimers", styles["SubSectionHeader"]))
    disclaimer_text = (

        """
        This automated audit parses Microsoft WordprocessingML (XML) structure, heading styles (Heading 1-9), and 
        numbering definitions to check structural and numbering alignment. It does not evaluate semantic accuracy or 
        prose quality, and deviations may stem from non-standard heading styles or manual numbering overrides. 
        Treat this report as a governance aid to be reviewed alongside human validation.
        """
    )
    story.append(Paragraph(_esc(disclaimer_text), styles["CorporateBody"]))

    try:
        doc.build(story)
        print(f"Success: Audit PDF report generated at: {os.path.abspath(output_filename)}")
    except Exception as exc:
        print(f"Error: PDF generation failed: {exc}")
        raise