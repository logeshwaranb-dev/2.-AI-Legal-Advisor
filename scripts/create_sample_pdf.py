
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from pathlib import Path

# USE CASE: Create a synthetic rental agreement PDF for project testing.
def create_sample_agreement():

    output_path = Path("data/sample_agreements/test_rental.pdf")

    output_path.parent.mkdir(parents=True, exist_ok=True)

    pdf = canvas.Canvas(str(output_path), pagesize=A4)

    pdf.setFont("Helvetica-Bold", 18)
    pdf.drawString(70, 780, "RENTAL AGREEMENT")

    pdf.setFont("Helvetica", 12)

    details = [
        "Owner: Arun Kumar",
        "Tenant: Rahul Sharma",
        "Monthly Rent: INR 12000",
        "Duration: 11 months",
        "Termination: 30 days notice"
    ]

    y_position = 730

    for detail in details:
        pdf.drawString(70, y_position, detail)
        y_position -= 30

    pdf.save()

    print(f"Sample agreement created: {output_path}")


if __name__ == "__main__":
    create_sample_agreement()
