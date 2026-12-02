# Business case: the DentAi Dental Clinic and DentAi

<!-- Assumption: the clinic figures below (no-show rate, budget, targets) are invented for the demo case. DentAi's own figures come from the evaluation in eval/. -->

## The clinic today
DentAi Dental Clinic is a family dental clinic at 12 Rue des Sourires, 75011 Paris: a general dentist who is also the clinic director (Dr Sara Haddad), an endodontist, an orthodontist two days a week, two dental hygienists and one receptionist. Patients speak French, English and Arabic. Most appointments are booked by phone during opening hours; the line is often busy and missed calls are lost patients. The receptionist answers the same questions about prices, opening hours, insurance and cancellations all day. About 10% of appointments are missed or cancelled late, and reminders are not sent systematically. The calendar and records are in desktop practice software; there is no online booking and only a basic website with no social media. Dental emergencies arrive by phone and must be triaged safely.

## DentAi, the clinic's AI receptionist
DentAi is a multi-agent chat receptionist built for the clinic: it answers questions from the clinic's own documents with citations, books and cancels appointments, recognises emergencies with fixed rules and tells patients who to call, and writes staff notes. It routes each task to the cheapest good-enough model (Gemini Flash-Lite, Gemini Flash, or a free local Qwen 2.5). Measured: same quality as always using the strong model at half the cost, about $0.003 per message, 3.8 s median reply. Limits today: a demo calendar, no real SMS or calls, no login on the API, and the triage script is not yet validated by a dentist.

## Goals and constraints for the next 3 years
Goals: answer every patient request 24/7 in three languages, halve no-shows, free the receptionist for patients in the clinic, grow new patients by 15% a year, keep emergency handling safe. Constraints: a small team with limited digital skills, a budget of about 65,000 EUR over 3 years, health data under GDPR and French health-data hosting rules, no tolerance for unsafe medical advice.
