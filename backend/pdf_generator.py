import io
import os
import tempfile
import base64
from datetime import datetime
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    Image, KeepTogether, HRFlowable
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from PIL import Image as PILImage


def generate_pdf_report(
    patient_name: str,
    symptoms: str,
    prediction: str,
    confidence: float,
    risk_level: str,
    recommendations: list,
    original_base64: str,
    heatmap_base64: str,
    created_at: str,
    # New rich fields (all optional for backward compatibility)
    causes: list = None,
    description: str = "",
    patient_message: str = "",
    urgency: str = "",
    follow_up: str = "",
    icd10: str = "",
) -> bytes:
    """
    Generates a comprehensive, professional clinical diagnosis report in PDF.
    Includes: disease overview, patient message, causes, Grad-CAM images,
    clinical recommendations, urgency level, follow-up plan, and ICD-10 code.
    """
    causes         = causes or []
    pdf_buffer     = io.BytesIO()
    report_id      = os.urandom(4).hex().upper()

    # ── Page setup ────────────────────────────────────────────────────────────
    doc = SimpleDocTemplate(
        pdf_buffer,
        pagesize=letter,
        leftMargin=40, rightMargin=40,
        topMargin=36,  bottomMargin=36
    )

    # ── Color palette ─────────────────────────────────────────────────────────
    NAVY    = colors.HexColor('#0F2554')
    BLUE    = colors.HexColor('#1E3A8A')
    TEAL    = colors.HexColor('#0E7490')
    RED     = colors.HexColor('#DC2626')
    AMBER   = colors.HexColor('#D97706')
    GREEN   = colors.HexColor('#16A34A')
    SLATE7  = colors.HexColor('#334155')
    SLATE5  = colors.HexColor('#64748B')
    SLATE3  = colors.HexColor('#CBD5E1')
    BGLIGHT = colors.HexColor('#F8FAFC')
    BGBLUE  = colors.HexColor('#EFF6FF')
    BGAMBER = colors.HexColor('#FFFBEB')
    BGRED   = colors.HexColor('#FEF2F2')
    BGGREEN = colors.HexColor('#F0FDF4')
    WHITE   = colors.white

    risk_color = RED if risk_level == "High" else (AMBER if risk_level == "Medium" else GREEN)
    risk_bg    = BGRED if risk_level == "High" else (BGAMBER if risk_level == "Medium" else BGGREEN)

    # ── Styles ─────────────────────────────────────────────────────────────────
    styles = getSampleStyleSheet()

    def mk(name, parent='Normal', **kw):
        return ParagraphStyle(name, parent=styles[parent], **kw)

    title_s  = mk('T', fontName='Helvetica-Bold', fontSize=20, leading=24,
                   textColor=NAVY, spaceAfter=3)
    sub_s    = mk('S', fontName='Helvetica', fontSize=9, leading=12,
                   textColor=SLATE5, spaceAfter=14)
    h2_s     = mk('H2', fontName='Helvetica-Bold', fontSize=12, leading=15,
                   textColor=BLUE, spaceBefore=10, spaceAfter=5)
    h3_s     = mk('H3', fontName='Helvetica-Bold', fontSize=10, leading=13,
                   textColor=TEAL, spaceBefore=6, spaceAfter=3)
    body_s   = mk('B', fontName='Helvetica', fontSize=9.5, leading=13.5,
                   textColor=SLATE7)
    small_s  = mk('SM', fontName='Helvetica', fontSize=8.5, leading=12,
                   textColor=SLATE5)
    bullet_s = mk('BU', fontName='Helvetica', fontSize=9.5, leading=13.5,
                   textColor=SLATE7, leftIndent=14, firstLineIndent=-10, spaceAfter=3)
    disc_s   = mk('D', fontName='Helvetica-Oblique', fontSize=7.5, leading=10.5,
                   textColor=SLATE5, spaceBefore=12)
    center_s = mk('C', fontName='Helvetica', fontSize=8, leading=11,
                   textColor=SLATE5, alignment=TA_CENTER)
    urgency_s = mk('U', fontName='Helvetica-Bold', fontSize=9, leading=12,
                    textColor=WHITE)

    story = []

    # ═══════════════════════════════════════════════════════════════════════════
    # SECTION 1 — Header Banner
    # ═══════════════════════════════════════════════════════════════════════════
    header_data = [[
        Paragraph(
            "<b>MEDISCAN AI</b><br/>"
            "<font color='#64748B' size='8'>Advanced Thoracic Radiograph Diagnostics</font>",
            mk('HL', fontName='Helvetica-Bold', fontSize=15, leading=19, textColor=BLUE)
        ),
        Paragraph(
            f"<b>Report ID:</b> {report_id}<br/>"
            f"<b>Date:</b> {created_at[:10]}&nbsp;&nbsp;"
            f"<b>Time:</b> {created_at[11:16]} UTC",
            mk('HR', fontName='Helvetica', fontSize=8.5, leading=13, textColor=SLATE5, alignment=TA_RIGHT)
        )
    ]]
    ht = Table(header_data, colWidths=[270, 270])
    ht.setStyle(TableStyle([
        ('LINEBELOW', (0,0), (-1,-1), 1.5, SLATE3),
        ('BOTTOMPADDING', (0,0), (-1,-1), 8),
        ('TOPPADDING', (0,0), (-1,-1), 0),
        ('VALIGN', (0,0), (-1,-1), 'BOTTOM'),
    ]))
    story.append(ht)
    story.append(Spacer(1, 12))

    # Main title
    story.append(Paragraph("CLINICAL DIAGNOSIS REPORT", title_s))
    story.append(Paragraph(
        "AI-assisted analysis of thoracic chest radiograph — "
        "Computer-aided detection using Convolutional Neural Networks with Grad-CAM explainability.",
        sub_s
    ))

    # ═══════════════════════════════════════════════════════════════════════════
    # SECTION 2 — Patient Information
    # ═══════════════════════════════════════════════════════════════════════════
    story.append(Paragraph("PATIENT INFORMATION", h2_s))
    pat_data = [
        [Paragraph("<b>Patient Name</b>", body_s), Paragraph(patient_name or "Not provided", body_s),
         Paragraph("<b>Scan Type</b>", body_s), Paragraph("Chest Radiograph (PA View)", body_s)],
        [Paragraph("<b>Reported Symptoms</b>", body_s), Paragraph(symptoms or "Not provided", body_s),
         Paragraph("<b>Referring System</b>", body_s), Paragraph("MediScan AI Portal", body_s)],
    ]
    pt = Table(pat_data, colWidths=[100, 175, 100, 165])
    pt.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), BGLIGHT),
        ('BOX', (0,0), (-1,-1), 0.5, SLATE3),
        ('INNERGRID', (0,0), (-1,-1), 0.3, SLATE3),
        ('PADDING', (0,0), (-1,-1), 7),
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
    ]))
    story.append(pt)
    story.append(Spacer(1, 12))

    # ═══════════════════════════════════════════════════════════════════════════
    # SECTION 3 — Primary Diagnosis Banner
    # ═══════════════════════════════════════════════════════════════════════════
    story.append(Paragraph("PRIMARY DIAGNOSIS", h2_s))
    diag_data = [[
        Paragraph(
            f"<font color='white'><b>AI DIAGNOSIS:</b></font><br/>"
            f"<font color='white' size='14'><b>{prediction.upper()}</b></font>",
            mk('DG', fontName='Helvetica-Bold', fontSize=9, leading=19, textColor=WHITE)
        ),
        Paragraph(
            f"<font color='white'><b>CONFIDENCE</b></font><br/>"
            f"<font color='white' size='14'><b>{confidence*100:.1f}%</b></font>",
            mk('CF', fontName='Helvetica-Bold', fontSize=9, leading=19, textColor=WHITE, alignment=TA_CENTER)
        ),
        Paragraph(
            f"<font color='white'><b>RISK LEVEL</b></font><br/>"
            f"<font color='white' size='14'><b>{risk_level.upper()}</b></font>",
            mk('RL', fontName='Helvetica-Bold', fontSize=9, leading=19, textColor=WHITE, alignment=TA_CENTER)
        ),
        Paragraph(
            f"<font color='white'><b>ICD-10 CODE</b></font><br/>"
            f"<font color='white' size='14'><b>{icd10 or 'N/A'}</b></font>",
            mk('IC', fontName='Helvetica-Bold', fontSize=9, leading=19, textColor=WHITE, alignment=TA_RIGHT)
        ),
    ]]
    dt = Table(diag_data, colWidths=[135, 130, 130, 145])
    dt.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), risk_color),
        ('PADDING', (0,0), (-1,-1), 10),
        ('BOX', (0,0), (-1,-1), 0, WHITE),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('LINEAFTER', (0,0), (2,0), 0.5, colors.HexColor('#FFFFFF44')),
    ]))
    story.append(dt)
    story.append(Spacer(1, 10))

    # Urgency strip
    if urgency:
        urg_data = [[Paragraph(f"⚠  {urgency}", mk('UU', fontName='Helvetica-Bold', fontSize=9,
                                                    leading=12, textColor=WHITE))]]
        ut = Table(urg_data, colWidths=[540])
        ut.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,-1), risk_color),
            ('PADDING', (0,0), (-1,-1), 6),
        ]))
        story.append(ut)
        story.append(Spacer(1, 10))

    # ═══════════════════════════════════════════════════════════════════════════
    # SECTION 4 — Disease Overview
    # ═══════════════════════════════════════════════════════════════════════════
    if description or patient_message:
        story.append(Paragraph("DISEASE OVERVIEW", h2_s))

    if description:
        story.append(Paragraph("<b>What is this condition?</b>", h3_s))
        story.append(Paragraph(description, body_s))
        story.append(Spacer(1, 6))

    if patient_message:
        msg_data = [[Paragraph(
            f"<b>📋 Message for the Patient:</b><br/>{patient_message}",
            mk('PM', fontName='Helvetica', fontSize=9.5, leading=14, textColor=SLATE7)
        )]]
        mt = Table(msg_data, colWidths=[540])
        mt.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,-1), BGBLUE),
            ('BOX', (0,0), (-1,-1), 0.8, BLUE),
            ('PADDING', (0,0), (-1,-1), 10),
        ]))
        story.append(mt)
        story.append(Spacer(1, 10))

    # ═══════════════════════════════════════════════════════════════════════════
    # SECTION 5 — Probable Causes
    # ═══════════════════════════════════════════════════════════════════════════
    if causes:
        story.append(Paragraph("PROBABLE CAUSES / ETIOLOGY", h2_s))
        cause_items = [Paragraph(f"• {c}", bullet_s) for c in causes]
        story.append(KeepTogether(cause_items))
        story.append(Spacer(1, 8))

    # ═══════════════════════════════════════════════════════════════════════════
    # SECTION 6 — Imaging Analysis (X-ray + Grad-CAM)
    # ═══════════════════════════════════════════════════════════════════════════
    temp_orig = tempfile.NamedTemporaryFile(delete=False, suffix=".jpg")
    temp_heat = tempfile.NamedTemporaryFile(delete=False, suffix=".jpg")
    try:
        orig_data = original_base64.split(",")[-1]
        heat_data = heatmap_base64.split(",")[-1]
        with open(temp_orig.name, "wb") as f: f.write(base64.b64decode(orig_data))
        with open(temp_heat.name, "wb") as f: f.write(base64.b64decode(heat_data))
        with PILImage.open(temp_orig.name) as im: im.resize((280, 280)).save(temp_orig.name, "JPEG")
        with PILImage.open(temp_heat.name) as im: im.resize((280, 280)).save(temp_heat.name, "JPEG")

        img_w, img_h = 2.65 * inch, 2.65 * inch
        imgs_data = [
            [Image(temp_orig.name, width=img_w, height=img_h),
             Image(temp_heat.name, width=img_w, height=img_h)],
            [Paragraph("Figure A: Original Chest Radiograph", center_s),
             Paragraph("Figure B: Grad-CAM Explainability Heatmap<br/>"
                        "<font size='7'>(Red/yellow = model attention zone)</font>", center_s)]
        ]
        it = Table(imgs_data, colWidths=[270, 270])
        it.setStyle(TableStyle([
            ('ALIGN', (0,0), (-1,-1), 'CENTER'),
            ('VALIGN', (0,0), (-1,-1), 'TOP'),
            ('BOTTOMPADDING', (0,0), (-1,0), 5),
            ('BOX', (0,0), (-1,0), 0.5, SLATE3),
        ]))
        story.append(KeepTogether([
            Paragraph("IMAGING ANALYSIS", h2_s),
            Paragraph(
                "The Grad-CAM heatmap highlights the specific anatomical regions (in red/orange) "
                "where the neural network identified density deviations or structural abnormalities. "
                "Red zones indicate highest model attention — these correspond to clinically suspicious areas.",
                body_s
            ),
            Spacer(1, 8),
            it
        ]))
    except Exception as e:
        print(f"PDF image render error: {e}")
        story.append(Paragraph("[Image Render Error: Scans could not be embedded]", small_s))
    story.append(Spacer(1, 12))

    # ═══════════════════════════════════════════════════════════════════════════
    # SECTION 7 — Clinical Recommendations
    # ═══════════════════════════════════════════════════════════════════════════
    story.append(Paragraph("CLINICAL RECOMMENDATIONS", h2_s))
    rec_items = []
    for i, rec in enumerate(recommendations, 1):
        rec_items.append(Paragraph(f"{i}. {rec}", bullet_s))
    story.append(KeepTogether(rec_items))
    story.append(Spacer(1, 10))

    # ═══════════════════════════════════════════════════════════════════════════
    # SECTION 8 — Follow-up Plan
    # ═══════════════════════════════════════════════════════════════════════════
    if follow_up:
        fu_data = [[Paragraph(
            f"<b>📅 Follow-Up Plan:</b><br/>{follow_up}",
            mk('FU', fontName='Helvetica', fontSize=9.5, leading=14, textColor=SLATE7)
        )]]
        ft = Table(fu_data, colWidths=[540])
        ft.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,-1), BGLIGHT),
            ('BOX', (0,0), (-1,-1), 0.8, TEAL),
            ('PADDING', (0,0), (-1,-1), 10),
        ]))
        story.append(ft)
        story.append(Spacer(1, 12))

    # ═══════════════════════════════════════════════════════════════════════════
    # SECTION 9 — Summary Table
    # ═══════════════════════════════════════════════════════════════════════════
    story.append(Paragraph("REPORT SUMMARY", h2_s))
    sum_data = [
        ["Field", "Value"],
        ["Patient Name",      patient_name or "N/A"],
        ["Diagnosis",         prediction],
        ["ICD-10 Code",       icd10 or "N/A"],
        ["Confidence",        f"{confidence*100:.1f}%"],
        ["Risk Level",        risk_level],
        ["Urgency",           urgency or "N/A"],
        ["Symptoms",          symptoms or "Not provided"],
        ["Scan Date",         created_at[:10]],
        ["Report ID",         report_id],
    ]
    sum_rows = [[
        Paragraph(str(row[0]), mk('SH', fontName='Helvetica-Bold', fontSize=9, textColor=BLUE)),
        Paragraph(str(row[1]), mk('SV', fontName='Helvetica', fontSize=9, textColor=SLATE7))
    ] if i > 0 else [
        Paragraph("<b>Field</b>", mk('SHH', fontName='Helvetica-Bold', fontSize=9, textColor=WHITE)),
        Paragraph("<b>Value</b>", mk('SVH', fontName='Helvetica-Bold', fontSize=9, textColor=WHITE))
    ] for i, row in enumerate(sum_data)]
    st = Table(sum_rows, colWidths=[150, 390])
    st.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), BLUE),
        ('BACKGROUND', (0,1), (-1,-1), BGLIGHT),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [WHITE, BGLIGHT]),
        ('BOX', (0,0), (-1,-1), 0.5, SLATE3),
        ('INNERGRID', (0,0), (-1,-1), 0.3, SLATE3),
        ('PADDING', (0,0), (-1,-1), 7),
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
    ]))
    story.append(st)
    story.append(Spacer(1, 16))

    # ═══════════════════════════════════════════════════════════════════════════
    # SECTION 10 — Disclaimer Footer
    # ═══════════════════════════════════════════════════════════════════════════
    story.append(HRFlowable(width="100%", thickness=0.5, color=SLATE3))
    story.append(Paragraph(
        "<b>Disclaimer:</b> This report is generated by MediScan AI — an AI-assisted diagnostic tool. "
        "It is intended as a decision-support aid ONLY and does not constitute a final medical diagnosis. "
        "All findings must be reviewed and confirmed by a licensed radiologist or clinician before any "
        "treatment decisions are made. In case of emergency, call your local emergency services immediately.",
        disc_s
    ))

    # Build
    doc.build(story)

    try:
        os.unlink(temp_orig.name)
        os.unlink(temp_heat.name)
    except Exception:
        pass

    pdf_bytes = pdf_buffer.getvalue()
    pdf_buffer.close()
    return pdf_bytes
