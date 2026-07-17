"""Generate FAQ PDF for RAG pipeline."""

from __future__ import annotations

import re
from pathlib import Path

from fpdf import FPDF

FAQ_CONTENT = """
MATCHDAY 360 STADIUM FAQ - FIFA WORLD CUP 2026

GATE INFORMATION
Gates A, B, and C are the main entrances to the stadium. Gates open 3 hours before kickoff.
Gate A serves Sections A and VIP areas. Gate B serves Section B and general admission.
Gate C serves Section C. Express entry lanes are available for digital ticket holders.

PROHIBITED ITEMS
The following items are prohibited inside the stadium: weapons of any kind, fireworks,
flares, smoke bombs, large umbrellas (compact umbrellas are allowed), outside alcohol,
professional cameras and recording equipment, drones, laser pointers, items larger than
40x40x20 centimeters, political banners, and any item that could be used as a projectile.

BAG POLICY
Small personal bags are permitted with maximum dimensions of 40x40x20 centimeters.
A clear bag policy is in effect. All bags are subject to security screening. Backpacks
larger than the permitted size must be checked at the bag check facility near Gate B.

TICKET POLICY
Digital tickets on the official FIFA app are the preferred entry method. Physical tickets
must have intact security holograms. Each ticket admits one person only. Re-entry is not
permitted unless the fan receives a hand stamp at the exit. Lost tickets should be reported
to Guest Services at the Lobby.

ACCESSIBILITY
All stadiums feature wheelchair-accessible entrances at every gate. Ramps and elevators
are available throughout the venue. Accessible seating is located in Row A of each section
with companion seats adjacent. Accessible restrooms are available at the Lobby, all Food
Courts, and within each section. Hearing loop systems are installed in all seating areas.
Service animals are welcome. Free wheelchair rental is available at the Lobby medical station.
Contact Guest Services for companion seating arrangements.

FOOD AND BEVERAGE
Food courts are located near Gates A and B (Food Court A and Food Court B). Options include
international cuisine, local specialties, vegetarian and vegan meals, halal options, and
allergen-free menus. Outside food and beverages are not permitted. Alcohol is sold at
designated concession stands with a limit of two drinks per transaction. Free water refill
stations are available throughout the concourse.

PARKING
Parking lots P1 through P4 surround the stadium. P1 and P2 are closest to main gates.
P3 offers EV charging stations. P4 is reserved for VIP ticket holders. Pre-book parking
online for guaranteed spots. Accessible parking is available in P1, P2, and P3 near entrances.

MEDICAL SERVICES
Medical stations are located at the Lobby, near each gate, and within every section.
First aid staff are available throughout the venue. AED devices are installed at all
medical points. For emergencies, contact the nearest steward or visit the Medical station
in the Lobby.

RESTROOMS
Restrooms are available at the Lobby, both Food Courts, and within all seating sections.
Accessible restrooms are clearly marked and available at all restroom locations.

WIFI AND CONNECTIVITY
Free stadium WiFi is available. Connect to the network named FIFA-Stadium-WiFi.
MatchDay 360 app features work offline for indoor navigation and seat finding.

MERCHANDISE
Official FIFA World Cup merchandise is available at stores in the Lobby and near all gates.
Payment by card is accepted everywhere. ATMs are located at the Lobby and Food Courts.

LOST AND FOUND
The Lost and Found office is located at Guest Services in the Lobby. It operates from
3 hours before kickoff until 2 hours after the match ends.

CODE OF CONDUCT
All fans are expected to respect players, officials, staff, and fellow supporters.
Discriminatory behavior, violence, and disorderly conduct will result in ejection and
potential banning. Smoking is only permitted in designated outdoor areas.

EMERGENCY PROCEDURES
In case of emergency, follow instructions from stadium staff and stewards. Emergency
exits are marked with green illuminated signs. Assembly points are located in parking
lots P2 and P3. Do not use elevators during fire emergencies unless directed by staff.

SUSTAINABILITY
FIFA World Cup 2026 is committed to carbon-neutral operations. Fans are encouraged to
use public transit, recycling bins are located throughout the venue, and plant-based
menu options are available at every food court.
"""


def _sanitize(text: str) -> str:
    """Replace non-latin-1 characters for Helvetica compatibility."""
    text = text.replace("\u2014", "-").replace("\u2019", "'").replace("\u2018", "'")
    return re.sub(r"[^\x00-\xFF]", "?", text)


def generate_faq_pdf(output_path: Path) -> None:
    """Generate the FAQ PDF file."""
    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.set_margins(15, 15, 15)
    pdf.add_page()
    pdf.set_font("Helvetica", size=10)

    for line in FAQ_CONTENT.strip().split("\n"):
        line = _sanitize(line.strip())
        if not line:
            pdf.ln(4)
            continue
        if line.isupper() and len(line) > 10:
            pdf.set_font("Helvetica", "B", 11)
            pdf.ln(5)
        else:
            pdf.set_font("Helvetica", size=10)
        pdf.multi_cell(180, 5, line)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    pdf.output(str(output_path))
    print(f"Generated: {output_path}")


if __name__ == "__main__":
    generate_faq_pdf(Path(__file__).resolve().parent.parent / "data" / "faq.pdf")
