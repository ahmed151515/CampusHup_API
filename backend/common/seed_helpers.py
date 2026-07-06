from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
import io
from django.core.files.base import ContentFile

def generate_pdf_file(filename: str, text: str) -> ContentFile:
    """
    Generate a valid PDF containing the specified text using ReportLab 
    and return it wrapped in a Django ContentFile.
    """
    buffer = io.BytesIO()
    c = canvas.Canvas(buffer, pagesize=letter)
    width, height = letter
    
    # Draw Title/Header
    c.setFont("Helvetica-Bold", 16)
    c.drawString(100, height - 100, f"CampusHub Seed Document: {filename}")
    
    # Draw Body Text
    c.setFont("Helvetica", 12)
    y_position = height - 130
    
    # Basic line wrapping & drawing
    for line in text.split("\n"):
        if y_position < 50:
            c.showPage()
            c.setFont("Helvetica", 12)
            y_position = height - 50
        c.drawString(100, y_position, line)
        y_position -= 15
        
    c.showPage()
    c.save()
    
    pdf_bytes = buffer.getvalue()
    buffer.close()
    
    return ContentFile(pdf_bytes, name=filename)
