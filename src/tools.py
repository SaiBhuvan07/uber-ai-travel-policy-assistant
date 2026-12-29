import csv
from pathlib import Path
from datetime import datetime

BASE_DIR = Path(__file__).resolve().parent.parent
EMPLOYEE_FILE = BASE_DIR / "data" / "employees.csv"

COUNTRY_POLICIES = {
    "India": {
        "currency": "INR",
        "limit": 2000
    },
    "US": {
        "currency": "USD",
        "limit": 75
    }
}


def get_employee(employee_id):
    """Find an employee using their employee ID."""
    with open(EMPLOYEE_FILE, "r", newline="", encoding="utf-8") as file:
        employees = csv.DictReader(file)

        for employee in employees:
            if employee["employee_id"].upper() == employee_id.upper():
                return employee

    return None


def check_employee_eligibility(employee_id):
    """Check whether an employee is eligible for travel reimbursement."""
    employee = get_employee(employee_id)

    if employee is None:
        return {
            "status": "not_found",
            "message": f"Employee {employee_id} was not found."
        }

    eligible = employee["eligibility_status"].lower() == "eligible"

    return {
        "employee_id": employee["employee_id"],
        "country": employee["country"],
        "employee_type": employee["employee_type"],
        "eligibility_status": employee["eligibility_status"],
        "eligible": eligible,
        "message": (
            "Employee is eligible for standard business travel reimbursement."
            if eligible
            else "Employee is not eligible for standard business travel reimbursement."
        )
    }


def validate_trip(
    employee_id,
    amount,
    trip_type="business",
    trip_time=None,
    business_purpose_approved=None,
    business_justification=None
):
    """Validate a business trip against employee and travel policies."""
    employee = get_employee(employee_id)

    if employee is None:
        return {
            "status": "not_found",
            "message": f"Employee {employee_id} was not found."
        }

    if employee["eligibility_status"].lower() != "eligible":
        return {
            "status": "ineligible",
            "employee_id": employee_id,
            "message": (
                "This employee cannot claim standard business travel reimbursement."
            )
        }

    if trip_type.lower() not in ["business", "airport"]:
        return {
            "status": "invalid_trip_type",
            "message": "Trip type must be business or airport."
        }

    if business_purpose_approved is not True:
        return {
            "status": "business_purpose_confirmation_required",
            "message": (
                "Please confirm whether this trip is for an approved business purpose."
            )
        }

    policy = COUNTRY_POLICIES[employee["country"]]
    limit = policy["limit"]
    currency = policy["currency"]

    if amount < 0:
        return {
            "status": "invalid_amount",
            "message": "Trip amount cannot be negative."
        }

    if trip_type.lower() == "airport":
        if not trip_time:
            return {
                "status": "trip_time_required",
                "message": "Please provide the airport trip time."
            }

        try:
            trip_datetime = datetime.strptime(trip_time, "%H:%M")
        except ValueError:
            return {
                "status": "invalid_time",
                "message": "Time must use HH:MM format, for example 23:30."
            }

        hour = trip_datetime.hour
        is_late_night = hour >= 22 or hour < 6

        if is_late_night and not business_justification:
            return {
                "status": "justification_required",
                "message": (
                    "Late-night airport trips require a business justification."
                )
            }

    if amount > limit:
        return {
            "status": "manager_approval_required",
            "employee_id": employee_id,
            "country": employee["country"],
            "trip_type": trip_type,
            "amount": amount,
            "currency": currency,
            "standard_limit": limit,
            "excess_amount": round(amount - limit, 2),
            "message": (
                f"The trip exceeds the {currency} {limit} standard limit. "
                "Additional manager approval is required."
            )
        }

    return {
        "status": "within_standard_limit",
        "employee_id": employee_id,
        "country": employee["country"],
        "trip_type": trip_type,
        "amount": amount,
        "currency": currency,
        "standard_limit": limit,
        "message": (
            "The eligible employee's approved business trip is within "
            "the country-specific standard limit."
        )
    }


def calculate_reimbursement(
    employee_id,
    amount,
    business_purpose_approved=None
):
    """Calculate the standard reimbursable amount and any excess."""
    employee = get_employee(employee_id)

    if employee is None:
        return {
            "status": "not_found",
            "message": f"Employee {employee_id} was not found."
        }

    if employee["eligibility_status"].lower() != "eligible":
        return {
            "status": "ineligible",
            "employee_id": employee_id,
            "standard_reimbursement": 0,
            "message": "Ineligible employees cannot claim standard reimbursement."
        }

    if business_purpose_approved is not True:
        return {
            "status": "business_purpose_confirmation_required",
            "message": "Please confirm the trip is for an approved business purpose."
        }

    if amount < 0:
        return {
            "status": "invalid_amount",
            "message": "Trip amount cannot be negative."
        }

    policy = COUNTRY_POLICIES[employee["country"]]
    limit = policy["limit"]

    standard_amount = min(amount, limit)
    excess_amount = max(amount - limit, 0)

    return {
        "status": (
            "manager_approval_required"
            if excess_amount > 0
            else "within_standard_limit"
        ),
        "employee_id": employee_id,
        "country": employee["country"],
        "currency": policy["currency"],
        "trip_amount": amount,
        "standard_limit": limit,
        "standard_reimbursement": round(standard_amount, 2),
        "excess_amount": round(excess_amount, 2),
        "message": (
            "The excess amount requires additional manager approval."
            if excess_amount > 0
            else "The amount is within the standard country limit."
        )
    }
