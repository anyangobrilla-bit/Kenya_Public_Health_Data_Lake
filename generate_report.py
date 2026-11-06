# ==========================================================
# PDF REPORT GENERATOR FOR PUBLIC HEALTH DATA LAKE ASSIGNMENT
# ==========================================================
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors

def create_assignment_pdf(filename="Kenya_Public_Health_Data_Lake_Report.pdf"):
    doc = SimpleDocTemplate(filename, pagesize=letter,
                            rightMargin=40, leftMargin=40,
                            topMargin=40, bottomMargin=40)
    story = []
    styles = getSampleStyleSheet()
    
    # Custom Styles
    title_style = ParagraphStyle(
        'TitleStyle', parent=styles['Heading1'],
        fontSize=15, textColor=colors.HexColor('#1A365D'),
        spaceAfter=4, alignment=1
    )
    subtitle_style = ParagraphStyle(
        'SubtitleStyle', parent=styles['Normal'],
        fontSize=10, textColor=colors.HexColor('#4A5568'),
        spaceAfter=12, alignment=1
    )
    heading_style = ParagraphStyle(
        'HeadingStyle', parent=styles['Heading2'],
        fontSize=11, textColor=colors.HexColor('#2B6CB0'),
        spaceBefore=10, spaceAfter=3
    )
    body_style = ParagraphStyle(
        'BodyStyle', parent=styles['Normal'],
        fontSize=9, textColor=colors.HexColor('#2D3748'),
        spaceAfter=5, leading=12
    )
    
    # Document Header - Showing ONLY your name
    story.append(Paragraph("DESIGN & IMPLEMENTATION OF A KENYAN PUBLIC HEALTH DATA LAKE", title_style))
    story.append(Paragraph("<b>Brilla Anyango</b>", subtitle_style))
    story.append(Spacer(1, 4))
    
    # 1. Executive Summary
    story.append(Paragraph("1. Executive Summary & Architecture Overview", heading_style))
    story.append(Paragraph(
        "This project establishes a scalable Public Health Data Lake for a fictional Kenyan health organization "
        "to monitor daily hospital admissions, immunization logs, and rural IoT water-quality sensors across multiple "
        "counties (Nairobi, Kisumu, Nakuru, Kiambu, Mombasa). The architecture implements a medallion design moving data "
        "progressively through Raw, Cleansed, and Curated zones to enable proactive epidemiological outbreak detection.", body_style))
    
    # 2. Medallion Zones
    story.append(Paragraph("2. Data Lake Zones (Medallion Architecture)", heading_style))
    story.append(Paragraph("• <b>Raw Zone (Bronze):</b> Immutable landing storage for raw CSV logs directly ingested from decentralized facilities.", body_style))
    story.append(Paragraph("• <b>Cleansed Zone (Silver):</b> Standardized records featuring duplicate removal, uniform text formatting, and median imputation for sensor missing values.", body_style))
    story.append(Paragraph("• <b>Curated Zone (Gold):</b> Aggregated relational tables structured for advanced analytics and executive dashboards.", body_style))
    
    # 3. Infrastructure Strategy
    story.append(Paragraph("3. Cloud vs. On-Premises Infrastructure Justification", heading_style))
    story.append(Paragraph(
        "A <b>Hybrid Cloud Architecture</b> is recommended. Cloud object storage provides elastic scalability to handle massive "
        "data surges during seasonal epidemics (e.g., cholera or malaria spikes) without upfront hardware costs. Local edge-caching "
        "on-premises ensures continuous operations for rural clinics facing intermittent internet connectivity.", body_style))
    
    # 4. Ingestion & Governance
    story.append(Paragraph("4. Data Ingestion, Governance & Compliance", heading_style))
    story.append(Paragraph("• <b>Ingestion Methods:</b> Daily batch uploads via secure SFTP/CSV connectors for hospital logs; real-time event streaming for rural IoT water sensors to catch contamination instantly.", body_style))
    story.append(Paragraph("• <b>Governance & DPA 2019 Compliance:</b> Fully aligned with Kenya's Data Protection Act. Implements role-based access control (RBAC), data anonymization, and version-controlled GitHub audit trails.", body_style))
    
    # 5. Outbreak Detection Workflows
    story.append(Paragraph("5. Example Analytical Query for Outbreak Detection", heading_style))
    story.append(Paragraph(
        "To correlate waterborne disease outbreaks with compromised water sources, the analytics layer executes multi-source SQL joins:", body_style))
    
    query_text = """<b>SQL Outbreak Detection Query:</b><br/>
    SELECT h.county, h.disease, COUNT(h.admission_id) as total_cases,<br/>
    &nbsp;&nbsp;&nbsp;&nbsp;AVG(w.ph_level) as avg_ph, SUM(CASE WHEN w.coliform_present = 'Yes' THEN 1 ELSE 0 END) as contaminated_reports<br/>
    FROM hospital_admissions_clean h<br/>
    JOIN water_quality_clean w ON h.county = w.county<br/>
    WHERE h.disease IN ('Cholera', 'Typhoid', 'Diarrhoea')<br/>
    GROUP BY h.county, h.disease HAVING COUNT(h.admission_id) > 10;"""
    story.append(Paragraph(query_text, body_style))
    
    # 6. Data Flow Summary
    story.append(Paragraph("6. Data Flow Architecture Summary", heading_style))
    story.append(Paragraph("<b>[IoT Water Sensors / Hospital Logs]</b> &rarr; [RAW ZONE] &rarr; [CLEANSED ZONE] &rarr; [CURATED ZONE] &rarr; <b>[Epidemiological Dashboards]</b>", body_style))
    
    doc.build(story)
    print(f"PDF successfully generated: {filename}")

if __name__ == "__main__":
    create_assignment_pdf()