
from src.models import Appointment, Patient, Staff
from src.constraints import validate_appointment


# Preferred appointment periods, represented in minutes after midnight.
PREFERRED_WINDOWS = {
    "early_morning": (480, 600),
    "morning": (480, 750),
    "late_morning": (600, 750),
    "afternoon": (750, 1080),
    "any": (480, 1080)
}

# Higher weights give patients greater priority in the objective.
URGENCY_WEIGHTS = {
    "Urgent": 3,
    "Long-term": 2,
    "Routine": 1
}


def greedy_schedule(
    patients: list[Patient],
    staff: list[Staff]
) -> tuple[list[Appointment], list[Patient]]:
    """Create a schedule using a greedy earliest-feasible-slot approach."""

    schedule = []

    # Prioritise urgency, then earlier deadlines.
    ordered_patients = sorted(
        patients,
        key=lambda patient: (
            URGENCY_WEIGHTS.get(patient.urgency, 1) * -1,
            patient.latest_start,
            len(patient.eligible_doctors)
        )
    )

    doctors = [member for member in staff if member.role == "doctor"]
    nurses = [member for member in staff if member.role == "nurse"]

    unscheduled = []

    for patient in ordered_patients:

        if patient.preferred_period not in PREFERRED_WINDOWS:
            unscheduled.append(patient)
            continue

        period_start, period_end = PREFERRED_WINDOWS[
            patient.preferred_period
        ]

        latest_start = min(
            patient.latest_start,
            period_end - patient.duration
        )

        scheduled = False

        # Search from the earliest acceptable time in 10-minute intervals.
        for start_time in range(
            period_start,
            latest_start + 1,
            10
        ):

            for doctor_id in patient.eligible_doctors:

                doctor_exists = any(
                    doctor.staff_id == doctor_id
                    for doctor in doctors
                )

                if not doctor_exists:
                    continue

                # Patients requiring a nurse must also have an available nurse.
                possible_nurses = nurses if patient.requires_nurse else [None]

                for nurse in possible_nurses:

                    appointment = Appointment(
                        patient_id=patient.patient_id,
                        doctor_id=doctor_id,
                        start_time=start_time,
                        duration=patient.duration,
                        nurse_id=nurse.staff_id if nurse else None
                    )

                    violations = validate_appointment(
                        appointment,
                        patient,
                        staff,
                        schedule
                    )

                    if not violations:
                        schedule.append(appointment)
                        scheduled = True
                        break

                if scheduled:
                    break

            if scheduled:
                break

        if not scheduled:
            unscheduled.append(patient)

    return schedule, unscheduled


def calculate_weighted_waiting_time(
    schedule: list[Appointment],
    patients: list[Patient]
) -> int:
    """Calculate total weighted waiting time in minutes."""

    patient_lookup = {
        patient.patient_id: patient
        for patient in patients
    }

    total_waiting_time = 0

    for appointment in schedule:
        patient = patient_lookup[appointment.patient_id]

        preferred_start = PREFERRED_WINDOWS[
            patient.preferred_period
        ][0]

        waiting_time = appointment.start_time - preferred_start

        weight = URGENCY_WEIGHTS.get(patient.urgency, 1)

        total_waiting_time += waiting_time * weight

    return total_waiting_time
