"""Turns a finished plan into a PDF the athlete can print or keep on a phone."""

from fpdf import FPDF

INK = (13, 15, 18)
GREY = (85, 92, 101)

# The built-in PDF fonts only know Western letters, so swap common extras.
SWAPS = {
    "\u2013": "-", "\u2014": "-", "\u2018": "'", "\u2019": "'", "\u201c": '"', "\u201d": '"',
    "\u2022": "-", "\u2026": "...", "\u2192": "to", "\u2265": "at least ", "\u2264": "up to ",
    "**": "",
}


def clean(text):
    for old, new in SWAPS.items():
        text = text.replace(old, new)
    return text.encode("latin-1", "replace").decode("latin-1")


class PlanPDF(FPDF):
    def footer(self):
        self.set_y(-14)
        self.set_font("Helvetica", size=8)
        self.set_text_color(*GREY)
        self.cell(0, 5, "CoachBot AI can be wrong. Check with a coach or doctor.")
        self.set_x(self.l_margin)
        self.cell(0, 5, f"Page {self.page_no()} of {{nb}}", align="R")


def write(pdf, text, size=10.5, style="", color=INK, indent=0, gap=1.5):
    """Write one paragraph, wrapped to the page width."""
    pdf.set_font("Helvetica", style, size)
    pdf.set_text_color(*color)
    pdf.set_x(pdf.l_margin + indent)
    pdf.multi_cell(0, size * 0.5, clean(text), align="L", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(gap)


def keep_together(pdf, parts):
    """Start a new page if these (text, size, style, indent) parts will not all fit."""
    height = 0
    for text, size, style, indent in parts:
        pdf.set_font("Helvetica", style, size)
        width = pdf.epw - indent
        height += pdf.multi_cell(width, size * 0.5, clean(text), dry_run=True, output="HEIGHT") + 2
    page_space = pdf.h - pdf.t_margin - pdf.b_margin
    if height < page_space and pdf.will_page_break(height):
        pdf.add_page()


def make_pdf(title, plan, profile, color, problems=()):
    """Return the PDF as bytes. `color` is the feature's colour, like #0F2797."""
    band = tuple(int(color[i:i + 2], 16) for i in (1, 3, 5))
    pdf = PlanPDF(format="A4")
    pdf.set_title(clean(title))
    pdf.set_margins(18, 16, 18)
    pdf.set_auto_page_break(True, margin=20)
    pdf.add_page()

    # Coloured band across the top
    pdf.set_font("Helvetica", "B", 20)
    lines = pdf.multi_cell(0, 9, clean(title), dry_run=True, output="LINES")
    pdf.set_fill_color(*band)
    pdf.rect(0, 0, pdf.w, 24 + 9 * len(lines), style="F")
    pdf.set_y(9)
    write(pdf, "CoachBot AI", 11, "B", (255, 255, 255), gap=1)
    pdf.set_font("Helvetica", "B", 20)
    pdf.multi_cell(0, 9, clean(title), align="L", new_x="LMARGIN", new_y="NEXT")
    pdf.set_y(30 + 9 * len(lines))

    if profile:
        facts = [f"Age {profile['Age']}", f"Goal: {profile['Main goal']}",
                 f"Intensity: {profile['Training intensity']}", f"Diet: {profile['Diet']}",
                 f"Allergies: {profile['Food allergies']}"]
        write(pdf, "   |   ".join(facts), 9, color=GREY, gap=0.5)
        if profile["Injuries or risk areas"] != "None":
            write(pdf, f"Injury: {profile['Injuries or risk areas']} ({profile['Injury status']})",
                  9, color=GREY, gap=0.5)
        pdf.ln(3)
    if problems:
        write(pdf, "Check before you use this plan: " + "; ".join(problems), 10.5, "B", (170, 20, 10), gap=3)
    write(pdf, plan.summary, 11, gap=5)

    for row in plan.plan:
        name, why = f"{row.when}: {row.activity}", f"Why: {row.why}"
        keep_together(pdf, [(name, 12, "B", 8), (row.details, 10.5, "", 8), (why, 9.5, "I", 8)])
        pdf.set_draw_color(*band)
        pdf.set_line_width(0.5)
        pdf.rect(pdf.l_margin, pdf.get_y() + 0.9, 4.2, 4.2)  # a box to tick with a pen
        write(pdf, name, 12, "B", band, indent=8, gap=1)
        write(pdf, row.details, indent=8, gap=1)
        write(pdf, why, 9.5, "I", GREY, indent=8, gap=4)

    safety = [*plan.safety, "Stop if you feel pain, dizzy or unwell, and tell someone near you."]
    for heading, items in (("Tips", plan.tips), ("Stay safe", safety)):
        keep_together(pdf, [(heading, 13, "B", 0)] + [(item, 10.5, "", 4) for item in items])
        write(pdf, heading, 13, "B", band, gap=1)
        for item in items:
            pdf.set_font("Helvetica", size=10.5)
            pdf.set_text_color(*INK)
            pdf.cell(4, 5.25, "-")
            write(pdf, item, indent=4, gap=0.8)
        pdf.ln(3)
    return bytes(pdf.output())
