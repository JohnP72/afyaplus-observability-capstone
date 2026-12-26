EVAL_DATASET = [
    {
        "id": "q1",
        "channel": "USSD",
        "feature": "Triage",
        "question": "What indicators require immediate escalation for pediatric fever?",
        "reference": (
            "Pediatric fever requires immediate clinical escalation if the child is under "
            "three months old, exhibits a temperature exceeding 39 degrees Celsius, displays "
            "persistent lethargy, or struggles with labored breathing patterns."
        )
    },
    {
        "id": "q2",
        "channel": "Mobile App",
        "feature": "Triage",
        "question": "What is the baseline observation duration for acute diarrhea before referral?",
        "reference": (
            "Initial monitoring is conducted for up to 48 hours for standard adult presentations. "
            "If symptoms persist past 48 hours, or are accompanied by severe dehydration or "
            "high fever, immediate escalation to a medical officer is mandatory."
        )
    },
    # Add remaining questions here...
]

# Each case contains an ID, channel, feature, question, and reference answer.
ADDITIONAL_CASES = [
    (
        "q3", "Web Portal", "Triage",
        "The AfyaPlus guide sends urgent cases to the duty clinician. "
        "This case is marked urgent. Where should it go?",
        "Route the urgent case to the duty clinician.",
    ),
    (
        "q4", "USSD", "Triage",
        "The AfyaPlus USSD guide sends incomplete intake forms to the review "
        "queue. A caller exits before finishing the form. What should happen?",
        "Mark the intake as incomplete and send it to the review queue.",
    ),
    (
        "q5", "Mobile App", "Triage",
        "AfyaPlus sends conflicting urgency labels to a clinician for review. "
        "The nurse marked a case urgent and the app marked it routine. "
        "What should the app do?",
        "Send the case to a clinician to review the conflicting urgency labels.",
    ),
    (
        "q6", "USSD", "Scheduling",
        "An AfyaPlus booking is confirmed when a booking reference appears. "
        "The screen says pending and shows no reference. Is the visit confirmed?",
        "The visit is still pending. A booking reference confirms it.",
    ),
    (
        "q7", "USSD", "Scheduling",
        "The USSD menu offers appointments at 09:00 and 11:00. The patient "
        "needs a slot after 10:00. Which should they choose?",
        "Choose the 11:00 appointment.",
    ),
    (
        "q8", "Mobile App", "Scheduling",
        "AfyaPlus keeps the original appointment active until a replacement "
        "is confirmed. The replacement is pending. Which appointment is active?",
        "The original appointment remains active until the replacement is confirmed.",
    ),
    (
        "q9", "Web Portal", "Scheduling",
        "The lab is closed Friday and the next available appointment shown "
        "is Monday at 08:30. What is the earliest slot shown?",
        "Monday at 08:30 is the earliest available slot shown.",
    ),
    (
        "q10", "Web Portal", "Scheduling",
        "The portal lists a follow-up for 14:00 East Africa Time at the Karen "
        "clinic. What time and location should the reminder include?",
        "The reminder should say 14:00 East Africa Time at the Karen clinic.",
    ),
    (
        "q11", "USSD", "Records Access",
        "The USSD menu shows the request status and reference number. Detailed "
        "records are available through the secure portal. Where should the "
        "patient view the detailed record?",
        "View the detailed record through the secure portal.",
    ),
    (
        "q12", "Mobile App", "Records Access",
        "The app says the record request is under review. Downloads are "
        "allowed after approval. What should the app tell the patient?",
        "The request is still under review. The record can be downloaded after approval.",
    ),
    (
        "q13", "Mobile App", "Records Access",
        "The verified profile shows two records dated 8 May and 12 May "
        "of the same year. Which is more recent?",
        "The record dated 12 May is more recent.",
    ),
    (
        "q14", "Web Portal", "Records Access",
        "AfyaPlus requires verified identity and recorded permission before "
        "releasing a record to a representative. Identity is verified, but "
        "permission is missing. What should the desk do?",
        "Hold the release until the representative's permission is recorded.",
    ),
    (
        "q15", "Web Portal", "Records Access",
        "The portal marks the discharge summary approved and the draft visit "
        "note pending. Only approved documents can be downloaded. Which "
        "document can the user download?",
        "The user can download the approved discharge summary.",
    ),
]

EVAL_DATASET.extend(
    {
        "id": case_id,
        "channel": channel,
        "feature": feature,
        "question": question,
        "reference": reference,
    }
    for case_id, channel, feature, question, reference in ADDITIONAL_CASES
)
