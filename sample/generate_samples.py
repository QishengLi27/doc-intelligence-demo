#!/usr/bin/env python3
"""Generate sample PDFs for the demo using ReportLab."""

from pathlib import Path
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.colors import HexColor
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image
)
from reportlab.lib.units import mm


def generate_contract():
    """Generate a 2-page service agreement with tables, clauses, and dates."""
    output = Path(__file__).parent / "contract.pdf"
    doc = SimpleDocTemplate(str(output), pagesize=A4)
    styles = getSampleStyleSheet()
    story = []

    # Title
    story.append(Paragraph("SERVICE AGREEMENT", styles["Title"]))
    story.append(Spacer(1, 5 * mm))

    # Section 1: Parties
    story.append(Paragraph("1. Parties", styles["Heading2"]))
    story.append(Paragraph(
        "This Service Agreement (the \"Agreement\") is entered into as of "
        "June 1, 2024 (the \"Effective Date\") by and between:",
        styles["BodyText"]
    ))
    story.append(Paragraph(
        "<b>Acme Technologies Inc.</b>, a Delaware corporation with its principal "
        "place of business at 100 Tech Park Drive, San Francisco, CA 94105 "
        "(\"Supplier\").",
        styles["BodyText"]
    ))
    story.append(Paragraph(
        "<b>Global Retail Corp.</b>, a New York corporation with its principal "
        "place of business at 500 Commerce Avenue, New York, NY 10001 "
        "(\"Buyer\").",
        styles["BodyText"]
    ))
    story.append(Spacer(1, 5 * mm))

    # Section 2: Payment Terms (with table)
    story.append(Paragraph("2. Payment Terms", styles["Heading2"]))
    story.append(Paragraph(
        "Buyer shall pay Supplier the fees set forth below. All invoices are "
        "payable within 30 days of receipt (\"Net 30\"). Late payments shall "
        "accrue interest at a rate of 2% per month on the outstanding balance.",
        styles["BodyText"]
    ))
    story.append(Spacer(1, 3 * mm))

    payment_data = [
        ["Service Item", "Amount (USD)", "Frequency", "Due Date"],
        ["Platform Hosting", "$12,500", "Monthly", "1st of each month"],
        ["API Integration Support", "$5,000", "Monthly", "15th of each month"],
        ["Custom Development", "$45,000", "One-time", "Upon milestone completion"],
        ["Annual Maintenance Fee", "$24,000", "Annually", "January 15"],
        ["Total Monthly Recurring", "$17,500", "", ""],
    ]
    payment_table = Table(payment_data, colWidths=[120, 80, 80, 100])
    payment_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), HexColor("#38bdf8")),
        ("TEXTCOLOR", (0, 0), (-1, 0), HexColor("#ffffff")),
        ("GRID", (0, 0), (-1, -1), 1, HexColor("#334155")),
        ("BACKGROUND", (0, -1), (-1, -1), HexColor("#1e293b")),
        ("TEXTCOLOR", (0, -1), (-1, -1), HexColor("#fbbf24")),
    ]))
    story.append(payment_table)
    story.append(Spacer(1, 5 * mm))

    # Section 3: Obligations
    story.append(Paragraph("3. Obligations", styles["Heading2"]))
    obligations = [
        ("3.1 Supplier Obligations", [
            "Deliver monthly platform uptime reports by the 5th of each month.",
            "Maintain 99.9% platform availability, excluding scheduled maintenance.",
            "Provide 48-hour response time for critical support tickets.",
            "Back up all Buyer data daily with 30-day retention.",
        ]),
        ("3.2 Buyer Obligations", [
            "Provide API access credentials within 5 business days of execution.",
            "Pay all undisputed invoices within the Net 30 payment term.",
            "Designate a technical point of contact for integration support.",
        ]),
    ]
    for heading, items in obligations:
        story.append(Paragraph(f"<b>{heading}</b>", styles["BodyText"]))
        for item in items:
            story.append(Paragraph(f"• {item}", styles["BodyText"]))
    story.append(Spacer(1, 5 * mm))

    # Section 4: Term and Termination
    story.append(Paragraph("4. Term and Termination", styles["Heading2"]))
    story.append(Paragraph(
        "This Agreement shall commence on the Effective Date and continue for "
        "an initial term of <b>24 months</b> (the \"Initial Term\"). Upon "
        "expiration of the Initial Term, this Agreement shall automatically "
        "renew for successive <b>12-month</b> periods unless either party "
        "provides written notice of non-renewal at least <b>90 days</b> prior "
        "to the end of the then-current term.",
        styles["BodyText"]
    ))
    story.append(Paragraph(
        "Either party may terminate this Agreement for material breach if the "
        "breaching party fails to cure such breach within <b>30 days</b> of "
        "receiving written notice thereof.",
        styles["BodyText"]
    ))
    story.append(Spacer(1, 5 * mm))

    # Section 5: Confidentiality
    story.append(Paragraph("5. Confidentiality", styles["Heading2"]))
    story.append(Paragraph(
        "Each party agrees to hold the other party's Confidential Information "
        "in strict confidence. Confidential Information includes all technical, "
        "business, and financial information disclosed by either party. The "
        "confidentiality obligations shall survive termination of this Agreement "
        "for a period of <b>5 years</b>.",
        styles["BodyText"]
    ))
    story.append(Spacer(1, 5 * mm))

    # Section 6: Limitation of Liability
    story.append(Paragraph("6. Limitation of Liability", styles["Heading2"]))
    story.append(Paragraph(
        "NEITHER PARTY SHALL BE LIABLE FOR ANY INDIRECT, INCIDENTAL, SPECIAL, "
        "OR CONSEQUENTIAL DAMAGES. Supplier's total aggregate liability under "
        "this Agreement shall not exceed the total fees paid by Buyer in the "
        "<b>12 months</b> preceding the claim. <b>The foregoing limitation "
        "shall not apply to damages arising from a party's gross negligence, "
        "willful misconduct, or breach of confidentiality obligations.</b>",
        styles["BodyText"]
    ))
    story.append(Spacer(1, 5 * mm))

    # Signature block
    story.append(Paragraph("IN WITNESS WHEREOF, the parties have executed this Agreement.", styles["BodyText"]))
    story.append(Spacer(1, 10 * mm))
    sig_data = [
        ["Supplier: Acme Technologies Inc.", "Buyer: Global Retail Corp."],
        ["Signature: _________________", "Signature: _________________"],
        ["Name: John Smith", "Name: Jane Doe"],
        ["Title: VP of Sales", "Title: Director of Procurement"],
        ["Date: June 1, 2024", "Date: June 1, 2024"],
    ]
    sig_table = Table(sig_data, colWidths=[220, 220])
    sig_table.setStyle(TableStyle([
        ("GRID", (0, 0), (-1, -1), 0, HexColor("#ffffff")),
    ]))
    story.append(sig_table)

    doc.build(story)
    print(f"  [generated] {output}")


def generate_invoice():
    """Generate a 1-page invoice with line items and tax calculation."""
    output = Path(__file__).parent / "invoice.pdf"
    doc = SimpleDocTemplate(str(output), pagesize=A4)
    styles = getSampleStyleSheet()
    story = []

    # Company header
    story.append(Paragraph("Acme Technologies Inc.", styles["Title"]))
    story.append(Paragraph("100 Tech Park Drive, San Francisco, CA 94105", styles["BodyText"]))
    story.append(Paragraph("Tax ID: 12-3456789 | Phone: (415) 555-0100", styles["BodyText"]))
    story.append(Spacer(1, 5 * mm))

    # Invoice details
    story.append(Paragraph("<b>INVOICE</b>", styles["Heading2"]))
    inv_data = [
        ["Invoice #: INV-2024-0042", "Date: July 15, 2024"],
        ["Customer: Global Retail Corp.", "Due Date: August 14, 2024 (Net 30)"],
        ["PO #: PO-2024-0891", "Period: July 1-31, 2024"],
    ]
    inv_table = Table(inv_data, colWidths=[220, 220])
    inv_table.setStyle(TableStyle([("GRID", (0, 0), (-1, -1), 0, HexColor("#ffffff"))]))
    story.append(inv_table)
    story.append(Spacer(1, 5 * mm))

    # Line items
    story.append(Paragraph("<b>Line Items</b>", styles["Heading3"]))
    line_data = [
        ["Item", "Description", "Qty", "Unit Price", "Total"],
        ["Platform Hosting", "Monthly cloud hosting (July 2024)", "1", "$12,500.00", "$12,500.00"],
        ["API Integration Support", "Technical support hours (July 2024)", "1", "$5,000.00", "$5,000.00"],
        ["Data Migration", "Legacy system data transfer", "1", "$8,500.00", "$8,500.00"],
        ["Training Session", "On-site staff training (2 days)", "2", "$2,500.00", "$5,000.00"],
    ]
    line_table = Table(line_data, colWidths=[90, 150, 40, 80, 80])
    line_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), HexColor("#38bdf8")),
        ("TEXTCOLOR", (0, 0), (-1, 0), HexColor("#ffffff")),
        ("GRID", (0, 0), (-1, -1), 1, HexColor("#334155")),
    ]))
    story.append(line_table)
    story.append(Spacer(1, 3 * mm))

    # Totals
    total_data = [
        ["", "", "", "Subtotal", "$31,000.00"],
        ["", "", "", "Tax (8.875%)", "$2,751.25"],
        ["", "", "", "Total Due", "$33,751.25"],
    ]
    total_table = Table(total_data, colWidths=[90, 150, 40, 80, 80])
    total_table.setStyle(TableStyle([
        ("GRID", (0, 0), (-1, -1), 1, HexColor("#334155")),
        ("BACKGROUND", (0, -1), (-1, -1), HexColor("#1e293b")),
        ("TEXTCOLOR", (0, -1), (-1, -1), HexColor("#4ade80")),
        ("FONTNAME", (3, -1), (-1, -1), "Helvetica-Bold"),
    ]))
    story.append(total_table)
    story.append(Spacer(1, 10 * mm))

    # Payment instructions
    story.append(Paragraph("<b>Payment Instructions</b>", styles["Heading3"]))
    story.append(Paragraph("Bank: First National Bank | Account: 9876543210 | Routing: 021000021", styles["BodyText"]))
    story.append(Paragraph("Please reference Invoice # INV-2024-0042 in all payments.", styles["BodyText"]))
    story.append(Spacer(1, 5 * mm))
    story.append(Paragraph("<i>Late payments accrue interest at 2% per month. Thank you for your business.</i>", styles["BodyText"]))

    doc.build(story)
    print(f"  [generated] {output}")


if __name__ == "__main__":
    generate_contract()
    generate_invoice()
    print("\n  Done! Run: python demo.py sample/contract.pdf")
