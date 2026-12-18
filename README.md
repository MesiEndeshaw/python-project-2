# DEBRE BIRHAN UNIVERSITY
## COLLEGE OF COMPUTING
### DEPARTMENT OF INFORMATION SYSTEMS

# PYTHON PROGRAMMING PROJECT DOCUMENTATION

## UNIVERSITY DORMITORY ALLOCATION AND MANAGEMENT SYSTEM

**Course:** Python Programming  
**Group:** 8  
**Submitted To:** Instructor Amdework Asefa  
**Submission Date:** December 2026

## GROUP MEMBERS

| No. | Full Name | ID Number |
|---|---|---|
| 1 | Meseret Endeshaw | 1802607 |
| 2 | Meklit Fekadu | 1802574 |
| 3 | Mekilit Kifle | 1802575 |
| 4 | Abenezer Kibru | 1802048 |

---

# 1. INTRODUCTION

The University Dormitory Allocation and Management System is a Python-based application developed to simplify university dormitory management. It uses Python and SQLite to manage student information, room details, and allocation records.

The system allows administrators to register students, manage dormitory rooms, allocate students to available rooms, record room vacations, and generate reports. It aims to reduce manual work, improve data accuracy, and make dormitory management more efficient.

# 2. PROBLEM STATEMENT

Traditional dormitory management using manual records creates several challenges, including:

- Difficulty managing large numbers of student records.
- Time-consuming registration and information searching.
- Difficulty identifying available rooms and beds.
- Possibility of exceeding room capacity.
- Difficulty ensuring gender compatibility during allocation.
- Challenges in tracking student room vacations.
- Risk of losing or misplacing records.

Therefore, the proposed system provides a computerized solution to improve student information management and room allocation.

# 3. OBJECTIVES OF THE PROJECT

## 3.1 General Objective

To develop a Python-based University Dormitory Allocation and Management System that simplifies student registration, room management, and student room allocation using an SQLite database.

## 3.2 Specific Objectives

1. To register and manage student information.
2. To view, search, update, and delete student records.
3. To register and manage dormitory rooms.
4. To display occupied and available beds.
5. To allocate students to compatible available rooms.
6. To prevent room overcapacity and duplicate active allocations.
7. To record student room vacations.
8. To maintain allocation history.
9. To generate dormitory occupancy reports.

# 4. TOOLS AND TECHNOLOGIES

| Technology | Purpose |
|---|---|
| Python | Main programming language used to develop the application. |
| SQLite | Database used to store student, room, and allocation information. |
| sqlite3 | Connects Python with the SQLite database. |
| datetime | Records allocation and vacation dates. |
| Google Colab / Python Environment | Used to write, execute, and test the program. |

# 5. SYSTEM DESIGN AND IMPLEMENTATION

## 5.1 System Design

The system uses three main database tables:

| Table | Description |
|---|---|
| Students | Stores student information such as ID, name, gender, and department. |
| Rooms | Stores room number, capacity, and gender classification. |
| Allocations | Stores student room assignments, allocation dates, and vacation dates. |

The tables are connected through primary keys and foreign keys.

## 5.2 System Modules

The system consists of five main modules:

1. **Student Management:** Registers, views, searches, updates, and deletes student records.
2. **Room Management:** Registers rooms and manages room capacity and availability.
3. **Room Allocation:** Assigns students to available rooms based on capacity and gender compatibility.
4. **Room Vacation:** Records students leaving their assigned rooms and updates room availability.
5. **Reporting:** Displays student information, room occupancy, and available beds.

## 5.3 System Testing

The system is tested to verify that its main functionalities work correctly.

| No. | Test Case | Expected Result |
|---|---|---|
| 1 | Register student | Student registered successfully. |
| 2 | Register room | Room registered successfully. |
| 3 | Allocate student | Student assigned to available room. |
| 4 | Allocate to full room | Allocation rejected. |
| 5 | Search student | Student information displayed. |
| 6 | Vacate room | Room availability updated. |
| 7 | Generate report | Occupancy information displayed. |

# 6. CONCLUSION

The University Dormitory Allocation and Management System is developed to simplify university dormitory administration. By using Python and SQLite, the system provides an organized way to manage student records, dormitory rooms, room allocations, and occupancy reports.

The project helps reduce manual work, improve data accuracy, prevent room overcapacity, and simplify student allocation. It also demonstrates the practical application of Python programming and database management in solving real-world problems.

# 7. REFERENCES

1. Python Software Foundation. *Python 3 Documentation*. https://docs.python.org/3/
2. Python Software Foundation. *SQLite3 Documentation*. https://docs.python.org/3/library/sqlite3.html
3. Python Software Foundation. *Datetime Documentation*. https://docs.python.org/3/library/datetime.html
4. SQLite Consortium. *SQLite Documentation*. https://www.sqlite.org/docs.html

---

**END OF PROJECT DOCUMENTATION**
