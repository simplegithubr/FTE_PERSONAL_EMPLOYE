"""
Invoice Image Generator
Creates simple invoice images for Instagram posts
"""

from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
from datetime import datetime
import os

def generate_invoice_image(invoice_number: str, amount: str, output_path: str = None) -> str:
    """
    Generate a simple invoice image for social media

    Args:
        invoice_number: Invoice number (e.g., INV/2026/00015)
        amount: Invoice amount (e.g., $600)
        output_path: Optional custom output path

    Returns:
        Path to generated image
    """
    # Create image (1080x1080 for Instagram)
    img = Image.new('RGB', (1080, 1080), color='#1a1a2e')
    draw = ImageDraw.Draw(img)

    # Try to use a nice font, fallback to default
    try:
        title_font = ImageFont.truetype("arial.ttf", 80)
        invoice_font = ImageFont.truetype("arial.ttf", 60)
        amount_font = ImageFont.truetype("arialbd.ttf", 120)
        label_font = ImageFont.truetype("arial.ttf", 40)
    except:
        title_font = ImageFont.load_default()
        invoice_font = ImageFont.load_default()
        amount_font = ImageFont.load_default()
        label_font = ImageFont.load_default()

    # Draw background gradient effect (simple rectangles)
    draw.rectangle([(0, 0), (1080, 400)], fill='#16213e')
    draw.rectangle([(0, 400), (1080, 680)], fill='#0f3460')
    draw.rectangle([(0, 680), (1080, 1080)], fill='#16213e')

    # Draw title
    title = "INVOICE GENERATED"
    title_bbox = draw.textbbox((0, 0), title, font=title_font)
    title_width = title_bbox[2] - title_bbox[0]
    draw.text(((1080 - title_width) / 2, 100), title, fill='#00d9ff', font=title_font)

    # Draw invoice number
    invoice_bbox = draw.textbbox((0, 0), invoice_number, font=invoice_font)
    invoice_width = invoice_bbox[2] - invoice_bbox[0]
    draw.text(((1080 - invoice_width) / 2, 250), invoice_number, fill='#ffffff', font=invoice_font)

    # Draw amount
    amount_bbox = draw.textbbox((0, 0), amount, font=amount_font)
    amount_width = amount_bbox[2] - amount_bbox[0]
    draw.text(((1080 - amount_width) / 2, 480), amount, fill='#00ff88', font=amount_font)

    # Draw status
    status = "Payment Pending"
    status_bbox = draw.textbbox((0, 0), status, font=label_font)
    status_width = status_bbox[2] - status_bbox[0]
    draw.text(((1080 - status_width) / 2, 750), status, fill='#ffaa00', font=label_font)

    # Draw footer
    footer = "Thank you for your business!"
    footer_bbox = draw.textbbox((0, 0), footer, font=label_font)
    footer_width = footer_bbox[2] - footer_bbox[0]
    draw.text(((1080 - footer_width) / 2, 900), footer, fill='#ffffff', font=label_font)

    # Save image
    if not output_path:
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        output_path = f'AI_Employee_Vault/Generated_Images/invoice_{invoice_number.replace("/", "-")}_{timestamp}.png'

    # Ensure directory exists
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)

    # Save
    img.save(output_path, 'PNG')

    return output_path


if __name__ == '__main__':
    import sys

    if len(sys.argv) < 3:
        print('Usage: python invoice_image_generator.py <invoice_number> <amount>')
        print('Example: python invoice_image_generator.py "INV/2026/00015" "$600"')
        sys.exit(1)

    invoice_num = sys.argv[1]
    amount = sys.argv[2]

    print(f'Generating invoice image...')
    print(f'Invoice: {invoice_num}')
    print(f'Amount: {amount}')

    output = generate_invoice_image(invoice_num, amount)
    print(f'Image saved: {output}')
