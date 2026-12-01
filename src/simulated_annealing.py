import math
import random

from dataclasses import replace

from src.models import Appointment, Patient, Staff
from src.constraints import validate_appointment
from src.greedy import (
    greedy_schedule,
    PREFERRED_WINDOWS,
    calculate_weighted_waiting_time
)

def generate_neighbour(schedule, patients, staff, rng):
    patient_lookup = {
        patient.patient_id: patient for patient in patients
    }

    current_appointment = rng.choice(schedule)
    patient = patient_lookup[current_appointment.patient_id]

    other_appointments = [
        appointment for appointment in schedule
        if appointment.patient_id != patient.patient_id
    ]

    period_start, period_end = PREFERRED_WINDOWS[
        patient.preferred_period
    ]

    latest_start = min(
        patient.latest_start,
        period_end - patient.duration
    )

    doctors = [
        member for member in staff
        if member.role == "doctor"
        and member.staff_id in patient.eligible_doctors
    ]

    nurses = [
        member for member in staff
        if member.role == "nurse"
    ] if patient.requires_nurse else [None]

    possible_moves = []

    for start_time in range(period_start, latest_start + 1, 10):
        for doctor in doctors:
            for nurse in nurses:
                candidate = Appointment(
                    patient_id=patient.patient_id,
                    doctor_id=doctor.staff_id,
                    start_time=start_time,
                    duration=patient.duration,
                    nurse_id=nurse.staff_id if nurse else None
                )

                if candidate == current_appointment:
                    continue

                violations = validate_appointment(
                    candidate,
                    patient,
                    staff,
                    other_appointments
                )

                if not violations:
                    possible_moves.append(candidate)

    if not possible_moves:
        return None

    new_appointment = rng.choice(possible_moves)

    new_schedule = [
        replace(appointment)
        for appointment in schedule
        if appointment.patient_id != patient.patient_id
    ]

    new_schedule.append(new_appointment)

    return new_schedule

def simulated_annealing(
    patients,
    staff,
    initial_temperature=100.0,
    cooling_rate=0.995,
    iterations=1000,
    seed=42
):
    rng = random.Random(seed)

    # Start with our existing Greedy solution
    current_schedule, unscheduled = greedy_schedule(patients, staff)

    current_score = calculate_weighted_waiting_time(
        current_schedule, patients
    )

    best_schedule = [
        replace(appointment) for appointment in current_schedule
    ]
    best_score = current_score

    temperature = initial_temperature

    for _ in range(iterations):
        if not current_schedule:
            break

        neighbour = generate_neighbour(
            current_schedule, patients, staff, rng
        )

        if neighbour is None:
            temperature *= cooling_rate
            continue

        neighbour_score = calculate_weighted_waiting_time(
            neighbour, patients
        )

        difference = neighbour_score - current_score

        # Always accept improvements.
        # Sometimes accept worse solutions to explore alternatives.
        if difference < 0 or rng.random() < math.exp(
            -difference / temperature
        ):
            current_schedule = neighbour
            current_score = neighbour_score

        # Keep track of the best solution found.
        if current_score < best_score:
            best_schedule = [
                replace(appointment)
                for appointment in current_schedule
            ]
            best_score = current_score

        temperature *= cooling_rate

        if temperature < 0.001:
            break

    return best_schedule, unscheduled