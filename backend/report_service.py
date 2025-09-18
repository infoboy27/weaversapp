from reportlab.lib.pagesizes import letter, A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image, PageBreak
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from reportlab.graphics.shapes import Drawing, Rect
from reportlab.graphics.charts.linecharts import HorizontalLineChart
from reportlab.graphics.charts.barcharts import VerticalBarChart
from datetime import datetime
import tempfile
import os
from typing import List, Any

def create_weavers_logo_drawing():
    """Create a simple WeaversNodes logo drawing."""
    drawing = Drawing(200, 50)
    
    # Background rectangle with gradient-like effect
    bg_rect = Rect(0, 10, 200, 30)
    bg_rect.fillColor = colors.Color(0.34, 0.76, 1.0, alpha=0.1)  # #57C3FF with transparency
    bg_rect.strokeColor = colors.Color(0.34, 0.76, 1.0)  # #57C3FF
    bg_rect.strokeWidth = 2
    drawing.add(bg_rect)
    
    return drawing

def generate_pdf_report(
    user_name: str,
    dashboard_data: Any,
    historical_data: List[Any],
    price_data: Any,
    time_filter: str = "monthly"
) -> str:
    """Generate a professional PDF report with WeaversNodes branding."""
    
    # Create temporary file
    temp_file = tempfile.NamedTemporaryFile(delete=False, suffix='.pdf')
    temp_file.close()
    
    # Create document
    doc = SimpleDocTemplate(
        temp_file.name,
        pagesize=A4,
        rightMargin=72,
        leftMargin=72,
        topMargin=72,
        bottomMargin=72
    )
    
    # Define styles
    styles = getSampleStyleSheet()
    
    # Custom styles with WeaversNodes branding
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Title'],
        fontSize=28,
        textColor=colors.Color(0.34, 0.76, 1.0),  # #57C3FF
        alignment=TA_CENTER,
        fontName='Helvetica-Bold',
        spaceAfter=30
    )
    
    subtitle_style = ParagraphStyle(
        'CustomSubtitle',
        parent=styles['Heading2'],
        fontSize=16,
        textColor=colors.Color(0.47, 0.32, 0.93),  # #7851EC
        alignment=TA_CENTER,
        fontName='Helvetica-Bold',
        spaceAfter=20
    )
    
    heading_style = ParagraphStyle(
        'CustomHeading',
        parent=styles['Heading2'],
        fontSize=18,
        textColor=colors.Color(0.10, 0.15, 0.20),  # #192633
        fontName='Helvetica-Bold',
        spaceAfter=15,
        spaceBefore=20
    )
    
    body_style = ParagraphStyle(
        'CustomBody',
        parent=styles['Normal'],
        fontSize=11,
        textColor=colors.black,
        fontName='Helvetica',
        spaceAfter=10,
        alignment=TA_LEFT
    )
    
    # Build document content
    story = []
    
    # Header with logo
    logo_drawing = create_weavers_logo_drawing()
    story.append(logo_drawing)
    story.append(Spacer(1, 20))
    
    # Title
    story.append(Paragraph("WeaversNodes", title_style))
    story.append(Paragraph("Professional POKT Portfolio Report", subtitle_style))
    story.append(Spacer(1, 30))
    
    # Report info
    report_info = f"""
    <b>Report Generated:</b> {datetime.now().strftime('%B %d, %Y at %I:%M %p')}<br/>
    <b>Account Holder:</b> {user_name}<br/>
    <b>Report Period:</b> {time_filter.title()}<br/>
    <b>Total Accounts:</b> {dashboard_data.total_accounts}
    """
    story.append(Paragraph(report_info, body_style))
    story.append(Spacer(1, 30))
    
    # Executive Summary
    story.append(Paragraph("Executive Summary", heading_style))
    
    summary_data = [
        ['Metric', 'Value', 'USD Value'],
        ['Total Balance', f"{dashboard_data.total_balance:,.2f} POKT", 
         f"${dashboard_data.total_balance_usd:,.2f}" if dashboard_data.total_balance_usd else "N/A"],
        ['Total Staked', f"{dashboard_data.total_staked:,.2f} POKT", 
         f"${dashboard_data.total_staked_usd:,.2f}" if dashboard_data.total_staked_usd else "N/A"],
        ['Daily Rewards', f"{dashboard_data.total_daily_rewards:,.2f} POKT", ""],
        ['Weekly Rewards', f"{dashboard_data.total_weekly_rewards:,.2f} POKT", ""],
        ['Monthly Rewards', f"{dashboard_data.total_monthly_rewards:,.2f} POKT", ""],
        ['Current POKT Price', f"${dashboard_data.pokt_price:.6f}" if dashboard_data.pokt_price else "N/A", 
         f"{dashboard_data.pokt_change_24h:+.2f}%" if dashboard_data.pokt_change_24h else "N/A"],
    ]
    
    summary_table = Table(summary_data, colWidths=[2*inch, 1.5*inch, 1.5*inch])
    summary_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.Color(0.34, 0.76, 1.0, alpha=0.3)),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.Color(0.10, 0.15, 0.20)),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 12),
        ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 1), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('GRID', (0, 0), (-1, -1), 1, colors.Color(0.8, 0.8, 0.8)),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.Color(0.95, 0.95, 0.95)])
    ]))
    
    story.append(summary_table)
    story.append(Spacer(1, 30))
    
    # Account Details
    if dashboard_data.accounts:
        story.append(Paragraph("Account Performance", heading_style))
        
        account_data = [['Account Name', 'Address', 'Balance (POKT)', 'Staked (POKT)', 'Daily Rewards']]
        
        for account in dashboard_data.accounts:
            account_data.append([
                account.name,
                f"{account.address[:12]}...{account.address[-8:]}",  # Truncate address
                f"{account.balance:,.2f}",
                f"{account.staked_balance:,.2f}",
                f"{account.daily_rewards:,.2f}"
            ])
        
        account_table = Table(account_data, colWidths=[1.2*inch, 1.8*inch, 1*inch, 1*inch, 1*inch])
        account_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.Color(0.47, 0.32, 0.93, alpha=0.3)),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 1), (-1, -1), 9),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('GRID', (0, 0), (-1, -1), 1, colors.Color(0.8, 0.8, 0.8)),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.Color(0.95, 0.95, 0.95)])
        ]))
        
        story.append(account_table)
        story.append(Spacer(1, 30))
    
    # Historical Data Summary
    if historical_data:
        story.append(Paragraph("Historical Performance", heading_style))
        
        # Calculate some basic statistics
        total_rewards = sum(metric.rewards for metric in historical_data)
        avg_balance = sum(metric.balance for metric in historical_data) / len(historical_data)
        
        historical_summary = f"""
        <b>Analysis Period:</b> Last {len(historical_data)} days with data<br/>
        <b>Total Rewards Earned:</b> {total_rewards:,.2f} POKT<br/>
        <b>Average Balance:</b> {avg_balance:,.2f} POKT<br/>
        <b>Data Points:</b> {len(historical_data)} metrics recorded
        """
        
        story.append(Paragraph(historical_summary, body_style))
        story.append(Spacer(1, 20))
    
    # Footer
    story.append(Spacer(1, 50))
    footer_style = ParagraphStyle(
        'Footer',
        parent=styles['Normal'],
        fontSize=10,
        textColor=colors.Color(0.5, 0.5, 0.5),
        alignment=TA_CENTER,
        fontName='Helvetica-Oblique'
    )
    
    footer_text = """
    <br/><br/>
    This report was generated by WeaversNodes - Professional POKT Portfolio Management<br/>
    Built with ❤️ for the Pocket Network community<br/>
    <br/>
    <b>Disclaimer:</b> This report is for informational purposes only. 
    Cryptocurrency investments carry inherent risks. Past performance does not guarantee future results.
    """
    
    story.append(Paragraph(footer_text, footer_style))
    
    # Build PDF
    doc.build(story)
    
    return temp_file.name


