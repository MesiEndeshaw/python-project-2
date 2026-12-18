*italicized text*# DEBRE BIRHAN UNIVERSITY

## COLLEGE OF COMPUTING

### DEPARTMENT OF INFORMATION SYSTEM

\<br>

# PYTHON PROGRAMMING PROJECT DOCUMENTATION

# UNIVERSITY DORMITORY ALLOCATION AND MANAGEMENT SYSTEM

\<br>

**Course:** Python Programming
**Group:** 8

**Submitted To:** Instructor Amdework Asefa

**Submission Date:**

---

## GROUP MEMBERS

| No. | Full Name        | ID Number |
| --- | ---------------- | --------- |
| 1   | Meseret Endeshaw | 1802607   |
| 2   | Meklit Fekadu    | 1802574   |
| 3   | Mekilit Kifle    | 1802575   |
| 4   | Abenezer Kibru   | 1802048   |

---

# 1. INTRODUCTION

The University Dormitory Allocation and Management System is a Python-based application designed to simplify and improve the management of university student dormitories.

The system uses Python programming language and SQLite database technology to manage student information, dormitory rooms, and room allocation records. It provides a menu-driven interface that allows authorized users to register students, view and update student information, manage rooms, allocate students to available rooms, record room vacations, and generate dormitory reports.

The system aims to reduce manual work, improve the organization of dormitory records, and make the student room allocation process more efficient and reliable.

# 2. PROBLEM STATEMENT

Managing university dormitories manually can create several challenges for dormitory administrators. Keeping student information, room details, and allocation records using paper-based methods can be time-consuming and difficult to maintain.

Some common problems include:

- Difficulty managing a large number of student records.
- Time-consuming student registration and information searching.
- Difficulty identifying available rooms and beds.
- Possibility of allocating more students than a room's capacity.
- Difficulty ensuring that students are assigned to rooms according to gender.
- Challenges in tracking students who have vacated their rooms.
- Difficulty preparing accurate dormitory occupancy reports.
- Risk of losing or misplacing manually recorded information.

To address these problems, the University Dormitory Allocation and Management System is developed to organize student and room information, simplify allocation activities, and maintain allocation records using a computerized database system.

# 3. OBJECTIVES OF THE PROJECT

## 3.1 General Objective

The general objective of this project is to develop a Python-based University Dormitory Allocation and Management System that simplifies student information management, dormitory room management, and student room allocation using an SQLite database.

## 3.2 Specific Objectives

The specific objectives are:

1. To register and store student information in a database.
2. To view, search, update, and delete student records.
3. To register and manage dormitory room information.
4. To display room capacity, occupied beds, and available beds.
5. To allocate registered students to compatible available rooms.
6. To prevent students from having multiple active room allocations.
7. To ensure gender compatibility between students and dormitory rooms.
8. To record room vacation and maintain allocation history.
9. To search and view student allocation records.
10. To generate reports about student registration and dormitory occupancy.

# 4. TOOLS AND TECHNOLOGIES

The following tools and technologies are used to develop the University Dormitory Allocation and Management System.

| Tools and Technologies            | Purpose                                                           |
| --------------------------------- | ----------------------------------------------------------------- |
| Python                            | Main programming language used to develop the system.             |
| SQLite                            | Database used to store student, room, and allocation information. |
| sqlite3                           | Python library used to connect and perform database operations.   |
| datetime                          | Used to record the date and time of room allocation.              |
| Google Colab / Python Environment | Used to write, execute, and test Python code.                     |

## 4.1 Python

Python is the main programming language used to develop the application. It handles the system logic, user input, validation, and menu operations.

## 4.2 SQLite

SQLite is used as the database management system. It stores information in a database file named `dormitory.db`. The database contains three main tables: Students, Rooms, and Allocations.

## 4.3 sqlite3 Library

The `sqlite3` library provides the connection between Python and the SQLite database. It is used to insert, retrieve, update, and delete records.

## 4.4 datetime Library

The `datetime` library is used to capture the current date and time when a student is allocated to a dormitory room.

## 4.5 Google Colab / Python Environment

The Python environment is used to write and execute the program and test its functionalities.

# 5. SYSTEM VISION

The vision of the University Dormitory Allocation and Management System is to provide a simple, organized, and reliable computerized solution for managing university dormitory activities.

The system aims to replace time-consuming manual record management with a database-supported application that makes student registration, room management, and room allocation easier.

In the future, the system can be expanded with additional features such as a graphical user interface, administrator authentication, online access, automated room allocation, and printable reports.

Ultimately, the system is intended to improve the accuracy, efficiency, and organization of university dormitory management.
