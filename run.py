
from src.dataset import create_sample_dataset
from src.greedy import greedy_schedule, calculate_weighted_waiting_time


def format_time(minutes):
    hours = minutes // 60
    mins = minutes % 60
    return f"{hours:02d}:{mins:02d}"


patients, staff = create_sample_dataset()

schedule, unscheduled = greedy_schedule(patients, staff)

print("\nGP APPOINTMENT SCHEDULE")
print("-" * 55)

for appointment in sorted(schedule, key=lambda x: x.start_time):
    print(
        f"{appointment.patient_id}: "
        f"{format_time(appointment.start_time)} - "
        f"{format_time(appointment.end_time)} | "
        f"Doctor: {appointment.doctor_id} | "
        f"Nurse: {appointment.nurse_id or 'None'}"
    )

print("-" * 55)

print(f"Scheduled patients: {len(schedule)}")
print(f"Unscheduled patients: {len(unscheduled)}")

print(
    "Weighted waiting time:",
    calculate_weighted_waiting_time(schedule, patients)
)
