from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas

def create_pdf(name, property_type, budget, estimate):
    filename = f"{name}_quotation.pdf"

    c = canvas.Canvas(filename, pagesize=letter)

    c.setFont("Helvetica-Bold", 16)
    c.drawString(180, 750, "Arune Interiors")

    c.setFont("Helvetica", 12)
    c.drawString(50, 700, f"Client Name: {name}")
    c.drawString(50, 680, f"Property Type: {property_type}")
    c.drawString(50, 660, f"Budget: ₹{budget}")
    c.drawString(50, 640, f"Estimated Cost: ₹{estimate}")

    c.drawString(50, 600, "Note: Final price may vary after discussion.")

    c.save()

    return filename