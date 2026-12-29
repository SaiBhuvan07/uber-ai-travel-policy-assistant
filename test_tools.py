from src.tools import (
    check_employee_eligibility,
    validate_trip,
    calculate_reimbursement
)

print("\n1. Employee eligibility")
print(check_employee_eligibility("EMP001"))

print("\n2. Ineligible employee")
print(check_employee_eligibility("EMP002"))

print("\n3. India trip within limit")
print(validate_trip(
    "EMP001",
    1500,
    business_purpose_approved=True
))

print("\n4. India trip above limit")
print(validate_trip(
    "EMP001",
    2500,
    business_purpose_approved=True
))

print("\n5. US reimbursement")
print(calculate_reimbursement(
    "EMP003",
    100,
    business_purpose_approved=True
))

print("\n6. Late-night airport trip without justification")
print(validate_trip(
    "EMP001",
    1500,
    trip_type="airport",
    trip_time="23:30",
    business_purpose_approved=True
))
