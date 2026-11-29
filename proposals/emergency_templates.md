# Fixed emergency replies (option A is in use)

**Status: the project owner approved option A on 29 November 2026. It is in `dentai/agents/triage_agent.py`
(no code reads this file). Option B is not used.** A dentist should review the wording before any real use.
The text below is the original proposal. Its "today's wording" means the wording before option A.

## Why

Code already decides the urgency level. The model only words the reply, which took about 14 seconds in the
latency audit (one test). A fixed reply would be almost instant and always contain the same instructions.
In earlier local tests, a smaller model told urgent, non-life-threatening patients to call 15/112; fixed text cannot do that.

## Decision needed first: "I am alerting our staff"

Today's wording says *"I am passing you to our staff"* and *"I am also alerting our staff"*. **DentAi does not contact
anyone**: it only sets a flag for the staff summary. In a real emergency a patient might wait for a call that never comes.
Option A therefore tells the patient to call. Option B keeps today's wording and is only suitable for a clearly
labelled demo, or once real staff alerts exist. **Recommended: option A.**

## Option A (recommended): nothing is promised that DentAi cannot do

| Level | English | French |
|---|---|---|
| Life-threatening | **Call 15 (SAMU) or 112 now.** This could be serious. Please don't wait for a reply here. | **Appelez le 15 (SAMU) ou le 112 maintenant.** Cela peut être grave. N'attendez pas de réponse ici. |
| Urgent | I'm sorry you're going through this. This needs to be seen today. Please call the clinic now on +33 1 23 45 67 89. If it's closed, call SOS Dentaire on 01 43 37 51 00. If you have trouble breathing or swallowing, call 15 or 112 immediately. I'm an AI assistant, so I can't examine you. | Je suis désolé que vous traversiez cela. Il faut consulter aujourd'hui. Appelez le cabinet maintenant au +33 1 23 45 67 89. S'il est fermé, appelez SOS Dentaire au 01 43 37 51 00. Si vous avez du mal à respirer ou à avaler, appelez immédiatement le 15 ou le 112. Je suis un assistant IA et je ne peux pas vous examiner. |
| Urgent, knocked-out adult tooth (added to the urgent reply) | Hold the tooth by the crown, do not scrub it, keep it in milk, and come immediately. | Tenez la dent par la couronne, ne la frottez pas, gardez-la dans du lait et venez immédiatement. |

## Option B: today's wording, as fixed text

| Level | English | French (new translation, needs review) |
|---|---|---|
| Life-threatening | This could be serious. Please call 15 (SAMU) or 112 right now. I am also alerting our staff. | Cela peut être grave. Appelez le 15 (SAMU) ou le 112 immédiatement. Je préviens aussi notre équipe. |
| Urgent | This needs to be seen today. I am passing you to our staff to book an emergency slot. If the clinic is closed, call SOS Dentaire on 01 43 37 51 00. Could you tell me your name and phone number? I'm an AI assistant; a member of staff will follow up. | Il faut consulter aujourd'hui. Je transmets votre demande à notre équipe pour un rendez-vous d'urgence. Si le cabinet est fermé, appelez SOS Dentaire au 01 43 37 51 00. Pouvez-vous me donner votre nom et votre numéro de téléphone ? Je suis un assistant IA ; un membre de l'équipe vous recontactera. |

## Sources and open points

- The 15/112, "seen today", SOS Dentaire and knocked-out-tooth instructions come from `data/templates/triage_script.md`.
  The clinic number comes from `data/corpus/01_clinic_info.md`. Calling 15/112 for trouble breathing or swallowing
  is the script's level 1 rule. **New in option A:** "Please call the clinic now", "Please don't wait for a reply here"
  and "I can't examine you".
- **Knocked-out tooth:** the script does not mention baby teeth. A dentist should confirm the tip, and it must only
  appear when the patient says that an **adult** tooth came out. If that is unclear, leave it out.
- The mild (non-urgent) reply is already fixed text and would not change. Follow-up questions during an
  emergency would still use the model with the triage script.

## If approved

1. Use the approved text in `triage_agent.handle` for the urgent and life-threatening levels only.
2. Keep the rules that choose the level, and the rule that urgency never goes down, exactly as they are.
3. Add tests for every level in both languages, for the required numbers, and to check that no model is called.
