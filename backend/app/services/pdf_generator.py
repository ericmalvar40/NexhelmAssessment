"""
PDF generation service.
Converts markdown report content to PDF format.
"""

import io
import re
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, ListFlowable, ListItem


class PDFGenerator:
    """
    Service for generating PDF documents from markdown content.
    """
    
    def __init__(self):
        self.styles = getSampleStyleSheet()
        self._setup_custom_styles()
    
    def _setup_custom_styles(self):
        """Set up custom paragraph styles for the PDF."""
        # Title style
        self.styles.add(ParagraphStyle(
            name='ReportTitle',
            parent=self.styles['Heading1'],
            fontSize=20,
            spaceAfter=20,
            textColor=colors.HexColor('#1c1917'),
        ))
        
        # Heading 2
        self.styles.add(ParagraphStyle(
            name='ReportH2',
            parent=self.styles['Heading2'],
            fontSize=14,
            spaceBefore=16,
            spaceAfter=8,
            textColor=colors.HexColor('#292524'),
        ))
        
        # Heading 3
        self.styles.add(ParagraphStyle(
            name='ReportH3',
            parent=self.styles['Heading3'],
            fontSize=12,
            spaceBefore=12,
            spaceAfter=6,
            textColor=colors.HexColor('#44403c'),
        ))
        
        # Body text
        self.styles.add(ParagraphStyle(
            name='ReportBody',
            parent=self.styles['Normal'],
            fontSize=10,
            leading=14,
            spaceBefore=4,
            spaceAfter=8,
            textColor=colors.HexColor('#57534e'),
        ))
        
        # Bullet item
        self.styles.add(ParagraphStyle(
            name='ReportBullet',
            parent=self.styles['Normal'],
            fontSize=10,
            leading=14,
            leftIndent=20,
            textColor=colors.HexColor('#57534e'),
        ))
    
    def generate_pdf(self, content: str, filename: str = "report") -> bytes:
        """
        Generate a PDF from markdown content.
        
        Args:
            content: Markdown formatted report content
            filename: Base filename for the PDF
            
        Returns:
            PDF file as bytes
        """
        buffer = io.BytesIO()
        
        doc = SimpleDocTemplate(
            buffer,
            pagesize=letter,
            rightMargin=0.75 * inch,
            leftMargin=0.75 * inch,
            topMargin=0.75 * inch,
            bottomMargin=0.75 * inch,
        )
        
        # Convert markdown to flowables
        flowables = self._markdown_to_flowables(content)
        
        # Build PDF
        doc.build(flowables)
        
        buffer.seek(0)
        return buffer.getvalue()
    
    def _markdown_to_flowables(self, content: str) -> list:
        """
        Convert markdown content to ReportLab flowables.
        
        Args:
            content: Markdown formatted text
            
        Returns:
            List of ReportLab flowables
        """
        flowables = []
        lines = content.split('\n')
        
        i = 0
        while i < len(lines):
            line = lines[i].strip()
            
            if not line:
                flowables.append(Spacer(1, 6))
                i += 1
                continue
            
            # Headers
            if line.startswith('# '):
                text = self._process_inline_formatting(line[2:])
                flowables.append(Paragraph(text, self.styles['ReportTitle']))
            elif line.startswith('## '):
                text = self._process_inline_formatting(line[3:])
                flowables.append(Paragraph(text, self.styles['ReportH2']))
            elif line.startswith('### '):
                text = self._process_inline_formatting(line[4:])
                flowables.append(Paragraph(text, self.styles['ReportH3']))
            
            # Bullet lists
            elif line.startswith('- ') or line.startswith('* '):
                # Collect all bullet items
                bullet_items = []
                while i < len(lines) and (lines[i].strip().startswith('- ') or lines[i].strip().startswith('* ')):
                    item_text = self._process_inline_formatting(lines[i].strip()[2:])
                    bullet_items.append(ListItem(Paragraph(item_text, self.styles['ReportBullet'])))
                    i += 1
                
                flowables.append(ListFlowable(
                    bullet_items,
                    bulletType='bullet',
                    leftIndent=10,
                    bulletFontSize=8,
                ))
                continue  # Skip the increment at the end
            
            # Numbered lists
            elif re.match(r'^\d+\.\s', line):
                # Collect all numbered items
                num_items = []
                while i < len(lines) and re.match(r'^\d+\.\s', lines[i].strip()):
                    item_text = re.sub(r'^\d+\.\s', '', lines[i].strip())
                    item_text = self._process_inline_formatting(item_text)
                    num_items.append(ListItem(Paragraph(item_text, self.styles['ReportBullet'])))
                    i += 1
                
                flowables.append(ListFlowable(
                    num_items,
                    bulletType='1',
                    leftIndent=10,
                ))
                continue  # Skip the increment at the end
            
            # Regular paragraph
            else:
                text = self._process_inline_formatting(line)
                flowables.append(Paragraph(text, self.styles['ReportBody']))
            
            i += 1
        
        return flowables
    
    def _process_inline_formatting(self, text: str) -> str:
        """
        Process inline markdown formatting (bold, italic, code).
        
        Args:
            text: Text with markdown formatting
            
        Returns:
            Text with ReportLab XML formatting
        """
        # Bold: **text** or __text__
        text = re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', text)
        text = re.sub(r'__(.+?)__', r'<b>\1</b>', text)
        
        # Italic: *text* or _text_
        text = re.sub(r'\*(.+?)\*', r'<i>\1</i>', text)
        text = re.sub(r'_(.+?)_', r'<i>\1</i>', text)
        
        # Code: `text`
        text = re.sub(r'`(.+?)`', r'<font face="Courier" size="9">\1</font>', text)
        
        # Escape special XML characters (but not our tags)
        text = text.replace('&', '&amp;')
        # Re-fix our tags that got broken
        text = text.replace('&amp;lt;', '&lt;').replace('&amp;gt;', '&gt;')
        
        return text

