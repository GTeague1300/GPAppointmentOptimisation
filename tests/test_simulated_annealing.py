from src.dataset import create_sample_dataset
from src.greedy import greedy_schedule, calculate_weighted_waiting_time
from src.simulated_annealing import simulated_annealing
from src.constraints import validate_appointment


def test_simulated_annealing_schedules_all_patients():
    patients, staff = create_sample_dataset()

    schedule, unscheduled = simulated_annealing(patients, staff)

    assert len(schedule) == 5
    assert len(unscheduled) == 0


def test_simulated_annealing_respects_constraints():
    patients, staff = create_sample_dataset()

    schedule, _ = simulated_annealing(patients, staff)

    patient_lookup = {
        patient.patient_id: patient for patient in patients
    }

    for appointment in schedule:
        patient = patient_lookup[appointment.patient_id]

        other_appointments = [
            item for item in schedule
            if item.patient_id != appointment.patient_id
        ]

        violations = validate_appointment(
            appointment,
            patient,
            staff,
            other_appointments
        )

        assert violations == []


def test_simulated_annealing_is_no_worse_than_greedy():
    patients, staff = create_sample_dataset()

    greedy_schedule_result, _ = greedy_schedule(patients, staff)
    sa_schedule, _ = simulated_annealing(patients, staff)

    greedy_score = calculate_weighted_waiting_time(
        greedy_schedule_result, patients
    )

    sa_score = calculate_weighted_waiting_time(
        sa_schedule, patients
    )

    assert sa_score <= greedy_score