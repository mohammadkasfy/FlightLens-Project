CREATE TABLE IF NOT EXISTS "tblEmp_details" (
    "Emp_Id" INTEGER PRIMARY KEY,
    "Name" TEXT NOT NULL,
    "Department" TEXT NOT NULL,
    "Date_Started" DATE NOT NULL,
    "Date_End" DATE,
    CHECK (
        "Date_End" IS NULL
        OR "Date_End" >= "Date_Started"
    )
);

CREATE TABLE IF NOT EXISTS "tblEmp_Salary" (
    "Emp_Id" INTEGER PRIMARY KEY REFERENCES "tblEmp_details" ("Emp_Id") ON DELETE CASCADE,
    "Basic" REAL NOT NULL CHECK ("Basic" >= 0),
    "Housing" REAL NOT NULL CHECK ("Housing" >= 0),
    "Transportation" REAL NOT NULL CHECK ("Transportation" >= 0),
    "Food" REAL NOT NULL CHECK ("Food" >= 0)
);

CREATE TABLE IF NOT EXISTS "tblEmp_Attendance" (
    "Emp_Id" INTEGER REFERENCES "tblEmp_details" ("Emp_Id") ON DELETE CASCADE,
    "Date" DATE,
    "Overtime" REAL NOT NULL DEFAULT 0 CHECK ("Overtime" >= 0),
    "Absence" INTEGER NOT NULL DEFAULT 0 CHECK ("Absence" IN (0, 1)),
    PRIMARY KEY ("Emp_Id", "Date")
);