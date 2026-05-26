"""
Seed script — run with: python seeder.py
Populates the DB with sample employees and groups.
"""
from datetime import datetime, timezone
from src.config.mongo import db, setup_indexes

GROUPS = [
    {
        "groupCode": "GRP001",
        "name": "Backend Engineering",
        "type": "DEPARTMENT",
        "status": "ACTIVE",
        "description": "All backend engineers",
        "createdAt": datetime.now(timezone.utc),
        "updatedAt": datetime.now(timezone.utc),
    },
    {
        "groupCode": "GRP002",
        "name": "Project Apollo",
        "type": "PROJECT",
        "status": "ACTIVE",
        "description": "Apollo project team",
        "createdAt": datetime.now(timezone.utc),
        "updatedAt": datetime.now(timezone.utc),
    },
    {
        "groupCode": "GRP003",
        "name": "Admin Access",
        "type": "ACCESS",
        "status": "ACTIVE",
        "description": "System administrators",
        "createdAt": datetime.now(timezone.utc),
        "updatedAt": datetime.now(timezone.utc),
    },
]

EMPLOYEES = [
    {
        "employeeCode": "EMP001",
        "firstName": "Arun",
        "lastName": "Kumar",
        "email": "arun.kumar@company.com",
        "phone": "9876543210",
        "designation": "Backend Engineer",
        "department": "Engineering",
        "status": "ACTIVE",
        "joiningDate": datetime(2024, 1, 15),
        "createdAt": datetime.now(timezone.utc),
        "updatedAt": datetime.now(timezone.utc),
    },
    {
        "employeeCode": "EMP002",
        "firstName": "Priya",
        "lastName": "Sharma",
        "email": "priya.sharma@company.com",
        "designation": "Frontend Engineer",
        "department": "Engineering",
        "status": "ACTIVE",
        "joiningDate": datetime(2024, 2, 1),
        "createdAt": datetime.now(timezone.utc),
        "updatedAt": datetime.now(timezone.utc),
    },
    {
        "employeeCode": "EMP003",
        "firstName": "Ramesh",
        "lastName": "Babu",
        "email": "ramesh.babu@company.com",
        "designation": "Sales Executive",
        "department": "Sales",
        "status": "ACTIVE",
        "joiningDate": datetime(2024, 3, 10),
        "createdAt": datetime.now(timezone.utc),
        "updatedAt": datetime.now(timezone.utc),
    },
    {
        "employeeCode": "EMP004",
        "firstName": "Meena",
        "lastName": "Devi",
        "email": "meena.devi@company.com",
        "designation": "HR Manager",
        "department": "HR",
        "status": "INACTIVE",
        "joiningDate": datetime(2023, 11, 20),
        "createdAt": datetime.now(timezone.utc),
        "updatedAt": datetime.now(timezone.utc),
    },
    {
        "employeeCode": "EMP005",
        "firstName": "Karthik",
        "lastName": "Raj",
        "email": "karthik.raj@company.com",
        "designation": "DevOps Engineer",
        "department": "Engineering",
        "status": "ON_NOTICE",
        "joiningDate": datetime(2023, 8, 5),
        "createdAt": datetime.now(timezone.utc),
        "updatedAt": datetime.now(timezone.utc),
    },
]


def seed():
    print("Clearing existing data...")
    db.employees.delete_many({})
    db.groups.delete_many({})
    db.employee_groups.delete_many({})

    setup_indexes()

    groups_result = db.groups.insert_many(GROUPS)
    print(f"Inserted {len(groups_result.inserted_ids)} groups")

    emps_result = db.employees.insert_many(EMPLOYEES)
    print(f"Inserted {len(emps_result.inserted_ids)} employees")

    # Assign first 2 employees to group 1, first to group 2
    from bson import ObjectId
    assignments = [
        {"employeeId": emps_result.inserted_ids[0], "groupId": groups_result.inserted_ids[0], "assignedAt": datetime.now(timezone.utc)},
        {"employeeId": emps_result.inserted_ids[1], "groupId": groups_result.inserted_ids[0], "assignedAt": datetime.now(timezone.utc)},
        {"employeeId": emps_result.inserted_ids[0], "groupId": groups_result.inserted_ids[1], "assignedAt": datetime.now(timezone.utc)},
    ]
    db.employee_groups.insert_many(assignments)
    print(f"Inserted {len(assignments)} assignments")
    print("✅ Seeding complete!")


if __name__ == "__main__":
    seed()
