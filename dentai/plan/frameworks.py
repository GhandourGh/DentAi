"""The course frameworks as fixed lists, and the team's reference plan for the clinic.

The reference plan is what the four plan steps return in mock mode, and what a step falls back to when a model
returns something unusable. It is the same analysis as Section 9 of the report.
"""

SOURCES = {
    "01_wade_2015_why_what_how.md": "Wade 2015",
    "02_peter_2018_seven_action_fields.md": "Peter 2018",
    "03_elia_2024_dt_canvas.md": "Elia et al. 2024",
    "04_peter_2024_digital_roadmap.md": "Peter 2024",
    "05_dentai_clinic_case.md": "Clinic case",
    # the original papers from the course corpus.zip, when present
    "Digital-Business-Transformation-a-Conceptual-Framework.pdf": "Wade 2015",
    "Digital-Transformation-Canvas-Marc-Peter-English.pdf": "Peter 2018",
    "The-Digital-Transformation-Canvas-a-Conceptual-Framework-for-2024-Business.pdf": "Elia et al. 2024",
    "DigitalProf-MKPeter-Digital-Roadmap-Template-Example-2024.pdf": "Peter 2024",
}

ACTION_FIELDS = ["Customer centricity", "New technologies", "Cloud and data", "Digital business development",
                 "Process engineering", "Digital leadership and culture", "Digital marketing"]          # Peter 2018
PIANO = ["Business model", "Structure", "People", "Processes", "IT capability", "Offerings", "Engagement model"]  # Wade 2015
AGILITY = ["Hyperawareness", "Informed decision making", "Fast execution"]                            # Wade 2015
CANVAS = [("Strategy", "Purpose"), ("Operational pillars", "Process"), ("Operational pillars", "People"),
          ("Operational pillars", "Platform"), ("Operational pillars", "Partners"), ("Value", "Product"),
          ("Value", "Performance"), ("Value", "Planet"), ("Pitfalls", "Protection"), ("Pitfalls", "Privacy")]  # Elia 2024
QUARTERS = 12   # 3 years


REFERENCE = {
    "case": {
        "organisation": "DentAi Dental Clinic, Paris",
        "summary": "A family dental clinic with 5 clinicians and one receptionist rolls out DentAi, its AI receptionist, "
                   "and grows it into a digital front desk over 3 years.",
        "goals": ["Answer every patient request 24/7 in French, English and Arabic", "Halve no-shows (about 10% to 5%)",
                  "Free the receptionist for patients in the clinic", "Grow new patients by 15% a year",
                  "Keep emergency handling safe"],
        "constraints": ["Small team with limited digital skills", "About 65,000 EUR over 3 years",
                        "Health data under GDPR and French hosting rules", "No unsafe medical advice"],
    },
    "queries": ["why transform drivers customers competitors technology", "digitization piano what to transform",
                "digital business agility how to transform", "7 action fields guiding questions",
                "Elia canvas purpose pillars value pitfalls", "digital roadmap template budget milestones"],
    "why": {
        "summary": "Patients expect answers and bookings at any hour; missed calls lose patients; the receptionist "
                   "repeats the same answers all day; emergencies need safe guidance out of hours. [Wade 2015] [Clinic case]",
        "drivers": [
            {"driver": "Customers", "text": "Patients expect to get answers and book at any hour, online and in their own language. Today they can only phone during opening hours. [Wade 2015]"},
            {"driver": "Competitors", "text": "Other clinics already offer online booking, so a phone-only clinic looks slower and harder to reach. [Wade 2015]"},
            {"driver": "Technology", "text": "Language models with RAG make a receptionist that answers from the clinic's own documents affordable: about 0.003 EUR per message. [Clinic case]"},
        ],
    },
    "what": [
        {"area": "Business model", "today": 2, "target": 3, "change": "No lost bookings at night or when the line is busy"},
        {"area": "Structure", "today": 2, "target": 3, "change": "A named owner for DentAi and a weekly review of its conversations"},
        {"area": "People", "today": 2, "target": 4, "change": "The receptionist moves from repeating answers to caring for patients and checking staff notes"},
        {"area": "Processes", "today": 1, "target": 4, "change": "Questions, bookings, reminders and triage handled by DentAi with fixed rules"},
        {"area": "IT capability", "today": 2, "target": 4, "change": "Knowledge base, routed models, cost and quality logs, link to the practice software"},
        {"area": "Offerings", "today": 1, "target": 3, "change": "A 24/7 receptionist in 3 languages, reminders, online booking"},
        {"area": "Engagement model", "today": 2, "target": 4, "change": "Website chat as a new touch-point with one consistent answer everywhere"},
    ],
    "how": [
        {"capability": "Hyperawareness", "text": "DentAi's logs show what patients ask, which questions end in \"I'm not certain\" and when emergencies arrive. [Wade 2015]"},
        {"capability": "Informed decision making", "text": "Every change is measured on the evaluation set, as for the routing choice. [Wade 2015]"},
        {"capability": "Fast execution", "text": "A fact changes by editing one document; tests run on every change, so small weekly releases are safe. [Wade 2015]"},
    ],
    "action_fields": [
        {"field": "Customer centricity", "today": "Phone only, during opening hours", "action": "DentAi answers 24/7 in 3 languages, with sources; launch on the website first. [Peter 2018]"},
        {"field": "New technologies", "today": "No AI, a basic website", "action": "Multi-agent DentAi with 3 routed models and a free local model. [Peter 2018]"},
        {"field": "Cloud and data", "today": "Desktop calendar; no data on patient questions", "action": "Connect DentAi to the practice software; use masked logs; EU or local hosting. [Peter 2018]"},
        {"field": "Digital business development", "today": "Bookings only by phone", "action": "Online booking and reminders through DentAi. [Peter 2018]"},
        {"field": "Process engineering", "today": "Same questions answered by hand; no systematic reminders", "action": "DentAi takes repeated questions and bookings; fixed triage and booking rules; staff notes. [Peter 2018]"},
        {"field": "Digital leadership and culture", "today": "Small team, limited digital skills", "action": "A named owner, short training, and a clear rule: staff make medical decisions, not DentAi. [Peter 2018]"},
        {"field": "Digital marketing", "today": "No social media, few reviews", "action": "Website FAQ from the same documents; review requests after visits. [Peter 2018]"},
    ],
    "canvas": [
        {"group": "Strategy", "element": "Purpose", "text": "Never miss a patient request and keep emergencies safe, while freeing staff time. [Elia et al. 2024]"},
        {"group": "Operational pillars", "element": "Process", "text": "Questions, booking, cancellation, reminders, emergency triage, staff handover."},
        {"group": "Operational pillars", "element": "People", "text": "Receptionist (main user), dentists (validate triage), director (owner), patients."},
        {"group": "Operational pillars", "element": "Platform", "text": "DentAi: 7 agents, Gemini Flash-Lite and Flash, local Qwen 2.5, Chroma, FastAPI, React."},
        {"group": "Operational pillars", "element": "Partners", "text": "IT provider for hosting and the practice-software link; model providers; data protection adviser."},
        {"group": "Value", "element": "Product", "text": "A 24/7 multilingual receptionist and online booking."},
        {"group": "Value", "element": "Performance", "text": "Fewer missed calls and no-shows, more bookings, less front-desk time, measured cost per message."},
        {"group": "Value", "element": "Planet", "text": "Cheapest good-enough model per task and caching, so less compute. [Elia et al. 2024]"},
        {"group": "Pitfalls", "element": "Protection", "text": "Access control, API login, audit log, model fallbacks."},
        {"group": "Pitfalls", "element": "Privacy", "text": "GDPR: DPIA, consent, masked logs, retention limits, EU or local hosting. [Elia et al. 2024]"},
    ],
    "vision": "Every patient gets a correct, sourced answer at any hour, in their language; emergencies always get safe, "
              "approved instructions; and staff spend their time with patients, not repeating answers. DentAi is the "
              "front desk of this vision. [Peter 2024]",
    "projects": [
        {"name": "Safety and privacy foundation", "field": "Cloud and data", "objective": "DPIA signed, EU or local hosting, API login, audit log",
         "kpi": "0 data incidents", "owner": "Director + data protection adviser", "investment": 8000, "running": 2000,
         "start": 1, "end": 2, "milestones": [{"label": "DPIA signed", "quarter": 1}, {"label": "Hosting and login ready", "quarter": 2}]},
        {"name": "DentAi pilot", "field": "Customer centricity", "objective": "Dentist validates the triage script; held-out test in 3 languages",
         "kpi": "100% emergency recall, at least 95% correct answers", "owner": "Director + Dr Haddad", "investment": 5000, "running": 0,
         "start": 1, "end": 2, "milestones": [{"label": "Triage script validated", "quarter": 1}, {"label": "Pilot with staff only", "quarter": 2}]},
        {"name": "Go-live on the website", "field": "New technologies", "objective": "DentAi answers patients 24/7 on the clinic website",
         "kpi": "70% of questions answered without staff by end of year 1", "owner": "Receptionist + IT partner", "investment": 7000, "running": 3000,
         "start": 3, "end": 4, "milestones": [{"label": "Soft launch", "quarter": 3}, {"label": "Full launch", "quarter": 4}]},
        {"name": "Staff handover and alerts", "field": "Process engineering", "objective": "Real SMS alert to the dentist on duty and a review queue for staff notes",
         "kpi": "Urgent cases seen by staff within 15 min in opening hours", "owner": "Dr Haddad", "investment": 4000, "running": 600,
         "start": 3, "end": 4, "milestones": [{"label": "Alerts tested", "quarter": 3}, {"label": "Alerts live", "quarter": 4}]},
        {"name": "Practice-software booking and reminders", "field": "Digital business development", "objective": "Bookings written to the real calendar; reminders 48 h before",
         "kpi": "40% of bookings online; no-shows from 10% to 5%", "owner": "Receptionist + IT partner", "investment": 12000, "running": 2000,
         "start": 5, "end": 8, "milestones": [{"label": "Calendar link", "quarter": 5}, {"label": "Reminders live", "quarter": 6}, {"label": "Review", "quarter": 8}]},
        {"name": "Team training and new roles", "field": "Digital leadership and culture", "objective": "Short training; the receptionist owns DentAi's weekly review",
         "kpi": "Staff satisfaction above 80%; phone time down 30%", "owner": "Director", "investment": 3000, "running": 0,
         "start": 2, "end": 6, "milestones": [{"label": "Training", "quarter": 2}, {"label": "Role review", "quarter": 6}]},
        {"name": "Patient channels and marketing", "field": "Digital marketing", "objective": "Website FAQ from the same documents, review requests, WhatsApp channel",
         "kpi": "+15% new patients a year; rating at least 4.6", "owner": "Receptionist", "investment": 6000, "running": 2400,
         "start": 6, "end": 12, "milestones": [{"label": "Website FAQ", "quarter": 6}, {"label": "WhatsApp channel", "quarter": 9}, {"label": "Review", "quarter": 12}]},
    ],
    "kpis": [
        {"name": "Emergency recall on the safety tests", "baseline": "not measured", "year1": "100%", "year3": "100%", "source": "Test suite"},
        {"name": "Questions answered without staff", "baseline": "0%", "year1": "70%", "year3": "85%", "source": "DentAi logs"},
        {"name": "Correct, sourced answers", "baseline": "not measured", "year1": "95%", "year3": "97%", "source": "Evaluator + held-out test"},
        {"name": "No-show rate", "baseline": "about 10%", "year1": "8%", "year3": "5%", "source": "Practice software"},
        {"name": "Bookings made online", "baseline": "0%", "year1": "15%", "year3": "40%", "source": "Booking agent logs"},
        {"name": "Model cost per message", "baseline": "n/a", "year1": "about 0.003 EUR", "year3": "lower with caching", "source": "DentAi cost log"},
    ],
}
