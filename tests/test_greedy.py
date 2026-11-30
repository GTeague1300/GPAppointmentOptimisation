
from src.dataset import create_sample_dataset
from src.greedy import greedy_schedule, calculate_weighted_waiting_time


def test_greedy_schedules_all_patients():
    patients, staff = create_sample_dataset()

    schedule, unscheduled = greedy_schedule(patients, staff)

    assert len(schedule) == 5
    assert len(unscheduled) == 0


def test_greedy_does_not_duplicate_patients():
    patients, staff = create_sample_dataset()

    schedule, unscheduled = greedy_schedule(patients, staff)

    patient_ids = [appointment.patient_id for appointment in schedule]

    assert len(patient_ids) == len(set(patient_ids))


def test_weighted_waiting_time():
    patients, staff = create_sample_dataset()

    schedule, unscheduled = greedy_schedule(patients, staff)

    result = calculate_weighted_waiting_time(schedule, patients)

    assert result >= 0
