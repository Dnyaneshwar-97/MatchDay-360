"""Generate the stadium FAQ PDF for the RAG pipeline."""

from __future__ import annotations

from pathlib import Path

from fpdf import FPDF


def generate_faq_pdf(output_path: str | Path | None = None) -> Path:
    """Create a multi-page stadium FAQ PDF with comprehensive content."""
    if output_path is None:
        output_path = Path(__file__).resolve().parent / "data" / "faq.pdf"
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=20)

    pdf.add_page()
    pdf.set_font("Helvetica", "B", 24)
    pdf.cell(0, 15, "FIFA World Cup 2026", new_x="LMARGIN", new_y="NEXT", align="C")
    pdf.set_font("Helvetica", "B", 18)
    pdf.cell(0, 12, "Stadium Fan Guide & FAQ", new_x="LMARGIN", new_y="NEXT", align="C")
    pdf.ln(5)
    pdf.set_font("Helvetica", "", 11)
    pdf.cell(0, 8, "MetLife Stadium - East Rutherford, New Jersey", new_x="LMARGIN", new_y="NEXT", align="C")
    pdf.cell(0, 8, "Official Match Day Information", new_x="LMARGIN", new_y="NEXT", align="C")
    pdf.ln(10)

    def sanitize(text: str) -> str:
        return text.replace("\u2014", "--").replace("\u2013", "-").replace("\u2018", "'").replace("\u2019", "'").replace("\u201c", '"').replace("\u201d", '"')

    def add_section_title(title: str) -> None:
        pdf.set_font("Helvetica", "B", 14)
        pdf.set_text_color(50, 98, 149)
        pdf.set_x(pdf.l_margin)
        pdf.cell(w=0, h=10, text=sanitize(title))
        pdf.ln(12)
        pdf.set_text_color(0, 0, 0)

    def add_body_text(text: str) -> None:
        pdf.set_font("Helvetica", "", 10)
        pdf.set_x(pdf.l_margin)
        pdf.multi_cell(w=0, h=6, text=sanitize(text))
        pdf.ln(3)

    def add_bullet(text: str) -> None:
        pdf.set_font("Helvetica", "", 10)
        pdf.set_x(pdf.l_margin)
        pdf.multi_cell(w=0, h=6, text="    - " + sanitize(text))

    # --- Section 1: Stadium Rules ---
    add_section_title("1. Stadium Rules and Code of Conduct")
    add_body_text(
        "All spectators must comply with the FIFA World Cup 2026 Stadium Regulations. "
        "By entering the stadium, you agree to these terms. Failure to comply may result "
        "in ejection and potential banning from future FIFA events."
    )
    add_bullet("Stand only in designated standing areas; keep aisles clear at all times")
    add_bullet("No smoking, vaping, or use of electronic cigarettes anywhere in the stadium")
    add_bullet("No discrimination, racism, xenophobia, or offensive behavior of any kind")
    add_bullet("Follow all instructions from stewards, security, and stadium personnel")
    add_bullet("Do not throw objects onto the pitch or into other spectator areas")
    add_bullet("No unauthorized entry onto the field of play")
    add_bullet("No commercial activities without prior FIFA authorization")
    add_bullet("Respect other fans; aggressive or threatening behavior will not be tolerated")
    add_bullet("Children under 14 must be accompanied by an adult")
    add_bullet("Keep your ticket or digital pass accessible at all times for verification")
    pdf.ln(5)

    # --- Section 2: Prohibited Items ---
    add_section_title("2. Prohibited Items")
    add_body_text(
        "The following items are strictly prohibited inside the stadium. All bags and "
        "persons are subject to security screening upon entry."
    )
    add_bullet("Weapons of any kind including knives, sharp objects, and pepper spray")
    add_bullet("Fireworks, flares, smoke bombs, or any pyrotechnic devices")
    add_bullet("Alcoholic beverages (only stadium-purchased beverages allowed)")
    add_bullet("Glass bottles, cans, and metal containers")
    add_bullet("Professional cameras with lenses longer than 200mm")
    add_bullet("Drones or any unmanned aerial vehicles (UAVs)")
    add_bullet("Large umbrellas (compact folding umbrellas are permitted)")
    add_bullet("Bags or backpacks larger than 40cm x 40cm x 20cm")
    add_bullet("Laser pointers or laser pens")
    add_bullet("Musical instruments larger than a hand drum (vuvuzelas are allowed)")
    add_bullet("Flags or banners larger than 2m x 1.5m, or with poles longer than 1m")
    add_bullet("Political, religious, or offensive signage or banners")
    add_bullet("Animals (except certified service animals with documentation)")
    add_bullet("Selfie sticks, tripods, and monopods")
    add_bullet("Chairs, stools, or large cushions")
    pdf.ln(3)

    add_body_text(
        "Permitted items: small clear bags, personal water bottles (empty, up to 500ml), "
        "sunscreen, baby supplies, small binoculars, and medically necessary items with "
        "documentation."
    )

    # --- Section 3: Gates and Entry ---
    pdf.add_page()
    add_section_title("3. Gates and Entry Information")
    add_body_text(
        "MetLife Stadium has three main entry gates. Gates open 3 hours before kickoff. "
        "We strongly recommend arriving at least 90 minutes early to avoid peak congestion."
    )

    add_bullet(
        "Gate A (West Entrance): Serves Section A (West Stand) and VIP areas. Nearest "
        "parking: Lot P2. Wheelchair-accessible ramp available. Recommended for premium "
        "ticket holders."
    )
    add_bullet(
        "Gate B (North Entrance): General admission and Section B (North Stand). "
        "Nearest parking: Lot P1. Direct shuttle drop-off point. Usually has the shortest "
        "wait times. Best gate for quick entry."
    )
    add_bullet(
        "Gate C (East Entrance): Serves Section C (East Stand). Nearest parking: Lot P3. "
        "Close to Food Court B. Family-friendly entry with dedicated family lanes."
    )
    pdf.ln(3)

    add_body_text(
        "Security Screening: All spectators pass through magnetometer screening and bag "
        "checks. Express lanes are available for fans without bags. Special entry lanes "
        "exist for wheelchair users, families with strollers, and elderly spectators."
    )

    add_body_text(
        "Re-entry Policy: Re-entry is permitted only with a valid hand stamp obtained at "
        "the exit point. Your original ticket must also be presented. Re-entry is subject "
        "to capacity limits."
    )

    # --- Section 4: Facilities ---
    add_section_title("4. Stadium Facilities")
    add_body_text("Restrooms:")
    add_bullet("Central restrooms located near the Main Lobby (highest capacity)")
    add_bullet("Additional restrooms near Gate A and Gate C")
    add_bullet("All restrooms have wheelchair-accessible stalls and baby changing facilities")
    add_bullet("Restroom crowd levels are displayed on digital screens throughout the stadium")
    pdf.ln(2)

    add_body_text("Food and Beverages:")
    add_bullet(
        "Food Court A (West Wing): International cuisine including Mexican, American, "
        "Japanese, and Italian options. Capacity: 200. Vegetarian and allergen-free "
        "menus available."
    )
    add_bullet(
        "Food Court B (East Wing): Local favorites including BBQ, vegan/vegetarian, "
        "Middle Eastern, and Asian fusion. Capacity: 180. Halal options available."
    )
    add_bullet("Beverage stands at all gates and in the main lobby area")
    add_bullet("Outside food and beverages are not permitted (medical exceptions apply)")
    add_bullet("Cashless payments only — all vendors accept credit/debit cards and mobile pay")
    pdf.ln(2)

    add_body_text("Other Facilities:")
    add_bullet("Free WiFi: Connect to 'FIFA-Stadium-WiFi' for complimentary high-speed internet")
    add_bullet("Merchandise shops at Gate A and Gate B areas")
    add_bullet("Lost and Found desk located at the Main Lobby")
    add_bullet("Fan Information centers at each gate")
    add_bullet("Mobile device charging stations near Food Courts A and B")
    add_bullet("ATMs available at the Main Lobby (cashless preferred)")

    # --- Section 5: Accessibility ---
    pdf.add_page()
    add_section_title("5. Accessibility Information")
    add_body_text(
        "MetLife Stadium is committed to providing an inclusive, accessible experience "
        "for all fans. The following accessibility features are available:"
    )
    add_bullet(
        "Wheelchair-Accessible Entrances: All three gates (A, B, C) have dedicated "
        "wheelchair access lanes with ramps. Gate B offers the most direct accessible route."
    )
    add_bullet(
        "Elevators: An elevator connects the Main Lobby to Section B. Additional "
        "accessible ramps connect Food Court A to Section A, and Food Court B to Section C."
    )
    add_bullet(
        "Wheelchair Seating: Designated wheelchair spaces with companion seats are "
        "available in all sections. Contact Guest Services for arrangements."
    )
    add_bullet(
        "Hearing Assistance: Induction loop (hearing loop) systems are installed in "
        "all seating sections. Compatible with T-coil hearing aids and cochlear implants."
    )
    add_bullet(
        "Visual Assistance: Audio description services are available for visually "
        "impaired fans. Guide dogs are welcome with documentation."
    )
    add_bullet(
        "Accessible Restrooms: All restroom locations include wheelchair-accessible "
        "stalls with grab bars and lowered sinks."
    )
    add_bullet(
        "Accessible Parking: Lots P1-P4 all have designated accessible parking spaces "
        "with blue-marked zones closest to gate entrances."
    )
    add_bullet(
        "Sensory Room: A quiet, low-stimulation room is available near the Medical "
        "Station for fans who need a sensory break."
    )
    add_bullet(
        "Sign Language Interpretation: Available upon request at Guest Services for "
        "major announcements and safety briefings."
    )
    pdf.ln(3)

    add_body_text(
        "MatchDay 360 Accessibility Mode: Our AI companion app includes a wheelchair "
        "navigation mode that automatically routes you via ramps and elevators, avoiding "
        "stairs. Enable this in the app settings or ask our AI assistant."
    )

    # --- Section 6: Parking ---
    add_section_title("6. Parking Information")
    add_body_text(
        "Four parking lots surround MetLife Stadium. Pre-booking online is strongly "
        "recommended for guaranteed spots and discounted rates."
    )
    add_bullet(
        "Lot P1 (North): 500 spots, $45/day. Closest to Gate B. Covered parking with "
        "shuttle service. 200m to stadium."
    )
    add_bullet(
        "Lot P2 (West): 750 spots, $40/day. Near Gate A. Open-air with direct walkway. "
        "350m to stadium. Best value."
    )
    add_bullet(
        "Lot P3 (East): 600 spots, $35/day. Near Gate C. EV charging stations available. "
        "Covered walkway. 500m to stadium. Family parking zone."
    )
    add_bullet(
        "Lot P4 (South): 400 spots, $50/day. Premium location nearest to exit. VIP parking "
        "with valet available. EV charging. 150m to stadium."
    )
    pdf.ln(2)

    add_body_text(
        "Shuttle Service: Free shuttles operate between P2, P3, Transit Hub, and Gate B "
        "every 10 minutes, starting 4 hours before and ending 2 hours after the match. "
        "All shuttles are wheelchair-accessible."
    )

    add_body_text(
        "Electric Vehicle Charging: P3 and P4 offer Level 2 and DC fast charging stations. "
        "Charging is complimentary on match days."
    )

    # --- Section 7: Emergency Information ---
    add_section_title("7. Emergency and Medical Services")
    add_body_text(
        "Your safety is our top priority. Please familiarize yourself with the following "
        "emergency procedures and services."
    )
    add_bullet(
        "Medical Station: Located near the Main Lobby, between the Restroom and Lobby areas. "
        "Staffed by certified paramedics and emergency physicians throughout the event."
    )
    add_bullet(
        "First Aid Points: Additional first aid locations at each gate entrance and in "
        "each seating section. Look for the green cross signage."
    )
    add_bullet(
        "AED Devices: Automated External Defibrillators are located at all medical points, "
        "gates, and in the Main Lobby. Staff trained in CPR are on standby."
    )
    add_bullet(
        "Emergency Exits: Clearly marked emergency exits are located at all gates and "
        "behind each seating section. Follow illuminated exit signs in case of evacuation."
    )
    add_bullet(
        "Evacuation Procedure: In the event of an evacuation, remain calm and follow "
        "steward instructions. Exit via the nearest emergency exit. Do not use elevators. "
        "Assembly points are in each parking lot."
    )
    pdf.ln(2)

    add_body_text("Emergency Contact Numbers:")
    add_bullet("Stadium Security Control Room: +1 (201) 555-0100")
    add_bullet("Medical Emergency (Stadium): +1 (201) 555-0150")
    add_bullet("Local Emergency Services (911)")
    add_bullet("FIFA Fan Helpline: +1 (800) FIFA-2026")
    add_bullet("Lost Child Hotline: +1 (201) 555-0175")

    # --- Section 8: Additional FAQ ---
    pdf.add_page()
    add_section_title("8. Frequently Asked Questions")

    add_body_text("Q: What time do gates open?")
    add_body_text(
        "A: Gates open 3 hours before kickoff. We recommend arriving at least 90 minutes "
        "early for the best experience and to avoid peak entry times."
    )

    add_body_text("Q: Can I bring my own food and drinks?")
    add_body_text(
        "A: Outside food and beverages are not permitted inside the stadium, except for "
        "medical necessities (baby formula, diabetic supplies, etc.) with documentation. "
        "Empty water bottles up to 500ml can be brought in and filled at water stations."
    )

    add_body_text("Q: Is there free WiFi in the stadium?")
    add_body_text(
        "A: Yes! Connect to 'FIFA-Stadium-WiFi' for complimentary high-speed internet. "
        "The MatchDay 360 app works on this network for real-time navigation, crowd "
        "monitoring, and AI-powered assistance."
    )

    add_body_text("Q: What happens if I lose my ticket?")
    add_body_text(
        "A: Digital tickets on the FIFA app can be re-downloaded anytime. For physical "
        "tickets, visit the Fan Information Center at any gate with your ID. Replacement "
        "may take 15-30 minutes for verification."
    )

    add_body_text("Q: Are there family-friendly areas?")
    add_body_text(
        "A: Yes! Gate C has dedicated family entry lanes with minimal wait times. The "
        "Family Zone near Section C offers kid-friendly activities, face painting, and "
        "a supervised play area. Baby changing facilities are in all restrooms."
    )

    add_body_text("Q: How do I report a safety concern?")
    add_body_text(
        "A: Report any safety concern to the nearest steward or security personnel. You "
        "can also call the Stadium Security Control Room at +1 (201) 555-0100 or use "
        "the MatchDay 360 app to send an alert."
    )

    add_body_text("Q: Is there public transportation to the stadium?")
    add_body_text(
        "A: Yes! NJ Transit runs special match day trains to MetLife Stadium from "
        "Secaucus Junction. Buses operate from Port Authority Bus Terminal in Manhattan. "
        "Service runs from 4 hours before to 2 hours after each match."
    )

    add_body_text("Q: What payment methods are accepted?")
    add_body_text(
        "A: The stadium is cashless. All vendors accept credit/debit cards (Visa, "
        "Mastercard, Amex), Apple Pay, Google Pay, and Samsung Pay. ATMs are "
        "available in the Main Lobby for cash withdrawals."
    )

    add_body_text("Q: Can I leave and re-enter the stadium?")
    add_body_text(
        "A: Yes, re-entry is permitted. Obtain a hand stamp at the exit point before "
        "leaving. You must present your original ticket and hand stamp to re-enter. "
        "Re-entry is subject to capacity limits."
    )

    add_body_text("Q: Where is the lost and found?")
    add_body_text(
        "A: The Lost and Found desk is located in the Main Lobby. During the event, "
        "items can be reported at any Guest Services point. After the event, contact "
        "the stadium at +1 (201) 555-0100."
    )

    add_body_text("Q: How does the MatchDay 360 AI assistant work?")
    add_body_text(
        "A: MatchDay 360 uses Gemini AI to provide personalized match day guidance. "
        "Ask about routes, crowd levels, food recommendations, seat finding, and more. "
        "The assistant supports multiple languages and adapts to your preferences."
    )

    add_body_text("Q: What accessibility features does the stadium offer?")
    add_body_text(
        "A: MetLife Stadium provides wheelchair-accessible entrances and ramps at all "
        "gates, elevators, designated wheelchair seating, hearing loops in all sections, "
        "audio description services, accessible restrooms, a sensory room, and sign "
        "language interpretation upon request."
    )

    pdf.output(str(output_path))
    return output_path


if __name__ == "__main__":
    path = generate_faq_pdf()
    print(f"FAQ PDF generated at: {path}")
