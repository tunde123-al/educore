import io
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm


def generate_receipt_pdf(payment):
    """Generate a simple PDF receipt for a FeePayment instance and return bytes.

    The function avoids importing views or URL configs to prevent circular imports.
    """
    buffer = io.BytesIO()
    c = canvas.Canvas(buffer, pagesize=A4)
    width, height = A4

    margin = 20 * mm
    y = height - margin

    c.setFont('Helvetica-Bold', 16)
    c.drawString(margin, y, 'Payment Receipt')
    y -= 12 * mm

    c.setFont('Helvetica', 11)
    c.drawString(margin, y, f'Receipt No: {getattr(payment, "receipt_number", "-")}')
    y -= 6 * mm
    c.drawString(margin, y, f'Date: {getattr(payment, "payment_date", "-")}')
    y -= 8 * mm

    student = getattr(payment, 'student', None)
    student_name = f'{student.first_name} {student.last_name}' if student else 'N/A'
    c.drawString(margin, y, f'Student: {student_name}')
    y -= 6 * mm

    fee = getattr(payment, 'student_fee', None)
    fee_name = getattr(getattr(fee, 'fee', None), 'name', 'N/A')
    c.drawString(margin, y, f'Fee: {fee_name}')
    y -= 6 * mm

    amount = getattr(payment, 'amount_paid', getattr(payment, 'amount', 0))
    c.drawString(margin, y, f'Amount Paid: ₦{amount}')
    y -= 6 * mm

    method = getattr(payment, 'payment_method', 'N/A')
    c.drawString(margin, y, f'Payment Method: {method}')
    y -= 12 * mm

    notes = getattr(payment, 'notes', '')
    if notes:
        c.drawString(margin, y, 'Notes:')
        y -= 6 * mm
        c.setFont('Helvetica-Oblique', 10)
        c.drawString(margin, y, str(notes))

    c.showPage()
    c.save()

    buffer.seek(0)
    return buffer.getvalue()