import csv
import os
import shutil
import sqlite3
import sys
import time
from contextlib import contextmanager
from datetime import datetime

if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

# ==============================================================================
# UNIVERSITY DORMITORY ALLOCATION & MANAGEMENT SYSTEM
# Google Colab & Terminal Compatible | Telebirr-Style Navigation | SQLite3
# ==============================================================================
def resolve_db_path():
    """Auto-mount Google Drive in Google Colab; fallback to local dormitory.db."""
    try:
        from google.colab import drive
        if not os.path.exists("/content/drive/MyDrive"):
            drive.mount("/content/drive")
        return "/content/drive/MyDrive/dormitory.db"
    except ImportError:
        return "dormitory.db"
    except Exception as e:
        print(f"Warning: Could not mount Google Drive ({e}). Using temporary local DB.")
        return "dormitory.db"


DB_NAME = resolve_db_path()
PAGE_SIZE = 10


# ==============================================================================
# 1. STYLING & COLAB-COMPATIBLE TERMINAL UI HELPERS
# ==============================================================================

class Style:
    RESET = "\033[0m"
    BOLD = "\033[1m"
    DIM = "\033[90m"
    CYAN = "\033[96m"
    BLUE = "\033[94m"
    GREEN = "\033[92m"
    YELLOW = "\033[93m"
    RED = "\033[91m"
    WHITE = "\033[97m"


def ctext(text, color):
    return f"{color}{text}{Style.RESET}"


def clear_screen():
    """Clear output cleanly in Google Colab/Jupyter or standard terminals."""
    sys.stdout.flush()
    try:
        from IPython.display import clear_output
        clear_output(wait=False)
        # Allow Colab's browser DOM to finish clearing before printing & calling input()
        time.sleep(0.15)
    except ImportError:
        os.system("cls" if os.name == "nt" else "clear")


def safe_input(prompt_text, color=Style.CYAN):
    """Print colored prompt, flush stdout, and call plain input() for Colab compatibility."""
    print(ctext(prompt_text, color), end="", flush=True)
    sys.stdout.flush()
    time.sleep(0.05)
    return input("")


def print_header(breadcrumb, title):
    clear_screen()
    width = 66
    print(ctext("╔" + "═" * width + "╗", Style.CYAN))
    app_title = "UNIVERSITY DORMITORY MANAGEMENT SYSTEM"
    print(ctext("║", Style.CYAN) + ctext(app_title.center(width), Style.BOLD + Style.WHITE) + ctext("║", Style.CYAN))
    print(ctext("╠" + "═" * width + "╣", Style.CYAN))
    nav_line = f" {breadcrumb}"
    print(ctext("║", Style.CYAN) + ctext(nav_line.ljust(width), Style.YELLOW) + ctext("║", Style.CYAN))
    print(ctext("╚" + "═" * width + "╝", Style.CYAN))
    print(ctext(f"\n  ▸ {title}", Style.BOLD + Style.BLUE))
    print(ctext("  " + "─" * 62, Style.DIM))


def msg_success(text):
    print(ctext(f"\n  ✔ {text}", Style.GREEN + Style.BOLD))


def msg_error(text):
    print(ctext(f"\n  ✖ {text}", Style.RED + Style.BOLD))


def msg_warning(text):
    print(ctext(f"\n  ⚠ {text}", Style.YELLOW))


def msg_info(text):
    print(ctext(f"  ℹ {text}", Style.CYAN))


def wait_for_back(message="Press [Enter] or [0] to go back..."):
    safe_input(f"\n  {message} ", Style.DIM)


def prompt_input(label, required=True, allow_back=True, default=None):
    """Prompt user for input; typing '0' cancels and returns None if allow_back=True."""
    hint = " [0=Back]" if allow_back else ""
    if default is not None:
        prompt_str = f"  {label} [{default}]{hint}: "
    else:
        prompt_str = f"  {label}{hint}: "

    while True:
        val = safe_input(prompt_str, Style.WHITE).strip()
        if allow_back and val == "0":
            return None
        if not val and default is not None:
            return default
        if required and not val:
            msg_error("This field cannot be empty.")
            continue
        return val


def prompt_gender(allow_back=True, default=None):
    while True:
        val = prompt_input("Gender (Male/Female)", required=(default is None), allow_back=allow_back, default=default)
        if val is None:
            return None
        gender = val.capitalize()
        if gender in ("Male", "Female"):
            return gender
        msg_error("Invalid gender. Please enter Male or Female.")


def prompt_positive_int(label, allow_back=True, default=None):
    while True:
        raw = prompt_input(label, required=(default is None), allow_back=allow_back, default=str(default) if default is not None else None)
        if raw is None:
            return None
        try:
            num = int(raw)
            if num > 0:
                return num
            msg_error("Please enter a positive number greater than 0.")
        except ValueError:
            msg_error("Invalid input. Please enter a whole number.")


def prompt_confirm(label="Are you sure?"):
    ans = safe_input(f"\n  {label} (yes/no): ", Style.YELLOW).strip().lower()
    return ans in ("yes", "y")


def render_table(headers, rows, col_colors=None, max_col_width=28):
    """
    Render a clean box-drawn table.
    col_colors: optional dict {col_index: callable(cell_str) -> color_code}
    Padding is computed BEFORE applying ANSI color codes to keep borders aligned.
    """
    def _fmt(cell):
        s = str(cell) if cell is not None else "-"
        if max_col_width and len(s) > max_col_width:
            return s[: max_col_width - 3] + "..."
        return s

    str_rows = [[_fmt(cell) for cell in row] for row in rows]
    widths = [len(h) for h in headers]
    for row in str_rows:
        for idx, cell in enumerate(row):
            if len(cell) > widths[idx]:
                widths[idx] = len(cell)

    def make_border(left, mid, right, fill="─"):
        return "  " + left + mid.join(fill * (w + 2) for w in widths) + right

    top = make_border("┌", "┬", "┐")
    sep = make_border("├", "┼", "┤")
    bot = make_border("└", "┴", "┘")

    print(ctext(top, Style.DIM))
    header_cells = [ctext(f" {h.ljust(widths[i])} ", Style.BOLD + Style.CYAN) for i, h in enumerate(headers)]
    print("  " + ctext("│", Style.DIM) + ctext("│", Style.DIM).join(header_cells) + ctext("│", Style.DIM))
    print(ctext(sep, Style.DIM))

    for row in str_rows:
        formatted = []
        for i, cell in enumerate(row):
            padded = f" {cell.ljust(widths[i])} "
            if col_colors and i in col_colors:
                color = col_colors[i](cell)
                formatted.append(ctext(padded, color) if color else padded)
            else:
                formatted.append(padded)
        print("  " + ctext("│", Style.DIM) + ctext("│", Style.DIM).join(formatted) + ctext("│", Style.DIM))

    print(ctext(bot, Style.DIM))


def paginate_table(breadcrumb, title, headers, rows, col_colors=None, page_size=PAGE_SIZE):
    """Telebirr-style paginated table view with [N] Next, [P] Prev, [0] Back."""
    if not rows:
        print_header(breadcrumb, title)
        msg_warning("No records found.")
        wait_for_back()
        return

    total = len(rows)
    total_pages = (total + page_size - 1) // page_size
    page = 1
    notice = None

    while True:
        print_header(breadcrumb, f"{title} (Total: {total})")
        render_table(headers, rows[(page - 1) * page_size : page * page_size], col_colors=col_colors)

        print(ctext(f"\n  Page {page} of {total_pages}", Style.DIM))
        nav_parts = []
        if page > 1:
            nav_parts.append(ctext("[P]", Style.YELLOW) + " Previous")
        if page < total_pages:
            nav_parts.append(ctext("[N]", Style.YELLOW) + " Next")
        nav_parts.append(ctext("[0]", Style.RED) + " Back")
        print("  " + "  |  ".join(nav_parts))
        if notice:
            msg_warning(notice)
            notice = None

        cmd = safe_input("\n  Select option: ", Style.CYAN).strip().lower()
        if cmd in ("0", "b", "back", ""):
            if cmd == "" and total_pages > 1 and page < total_pages:
                page += 1
                continue
            break
        elif cmd in ("n", "next") and page < total_pages:
            page += 1
        elif cmd in ("p", "prev") and page > 1:
            page -= 1
        else:
            notice = "Invalid option. Use [N], [P], or [0] to go back."


# ==============================================================================
# 2. DATABASE CONNECTION & SCHEMA
# ==============================================================================

@contextmanager
def get_db(immediate=False):
    conn = sqlite3.connect(DB_NAME)
    conn.execute("PRAGMA foreign_keys = ON;")
    if immediate:
        conn.execute("BEGIN IMMEDIATE;")
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def create_tables():
    with get_db() as conn:
        cur = conn.cursor()

        cur.execute("""
            CREATE TABLE IF NOT EXISTS students (
                student_id TEXT PRIMARY KEY,
                full_name TEXT NOT NULL,
                gender TEXT NOT NULL CHECK(gender IN ('Male', 'Female')),
                department TEXT NOT NULL,
                year_level INTEGER NOT NULL CHECK(year_level > 0),
                phone TEXT,
                is_active INTEGER NOT NULL DEFAULT 1
            )
        """)

        cur.execute("""
            CREATE TABLE IF NOT EXISTS rooms (
                room_id INTEGER PRIMARY KEY AUTOINCREMENT,
                block_name TEXT NOT NULL,
                room_number TEXT NOT NULL,
                capacity INTEGER NOT NULL CHECK(capacity > 0),
                gender TEXT NOT NULL CHECK(gender IN ('Male', 'Female')),
                is_active INTEGER NOT NULL DEFAULT 1,
                UNIQUE(block_name, room_number)
            )
        """)

        cur.execute("""
            CREATE TABLE IF NOT EXISTS allocations (
                allocation_id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_id TEXT NOT NULL,
                room_id INTEGER NOT NULL,
                allocation_date TEXT NOT NULL,
                vacated_date TEXT,
                status TEXT NOT NULL DEFAULT 'Active' CHECK(status IN ('Active', 'Vacated')),
                FOREIGN KEY(student_id) REFERENCES students(student_id),
                FOREIGN KEY(room_id) REFERENCES rooms(room_id)
            )
        """)

        # Lightweight migrations if opening an older dormitory.db
        student_cols = {row[1] for row in cur.execute("PRAGMA table_info(students)")}
        if "is_active" not in student_cols:
            cur.execute("ALTER TABLE students ADD COLUMN is_active INTEGER NOT NULL DEFAULT 1")

        room_cols = {row[1] for row in cur.execute("PRAGMA table_info(rooms)")}
        if "is_active" not in room_cols:
            cur.execute("ALTER TABLE rooms ADD COLUMN is_active INTEGER NOT NULL DEFAULT 1")

        alloc_cols = {row[1] for row in cur.execute("PRAGMA table_info(allocations)")}
        if "vacated_date" not in alloc_cols:
            cur.execute("ALTER TABLE allocations ADD COLUMN vacated_date TEXT")


# ==============================================================================
# 3. STUDENT MANAGEMENT
# ==============================================================================

def add_student():
    print_header("Main > Students > Register", "Register New Student")

    student_id = prompt_input("Student ID (e.g. dbu1802427)")
    if student_id is None:
        return
    student_id = student_id.upper()

    full_name = prompt_input("Full Name")
    if full_name is None:
        return

    gender = prompt_gender()
    if gender is None:
        return

    department = prompt_input("Department")
    if department is None:
        return

    year_level = prompt_positive_int("Year Level")
    if year_level is None:
        return

    phone = prompt_input("Phone Number (optional)", required=False)
    if phone is None:
        return

    try:
        with get_db() as conn:
            cur = conn.cursor()
            cur.execute("SELECT is_active FROM students WHERE student_id = ?", (student_id,))
            existing = cur.fetchone()
            if existing:
                if existing[0] == 0:
                    msg_warning("This Student ID exists as an archived record.")
                    if prompt_confirm("Reactivate and update this student?"):
                        cur.execute("""
                            UPDATE students
                            SET full_name = ?, gender = ?, department = ?,
                                year_level = ?, phone = ?, is_active = 1
                            WHERE student_id = ?
                        """, (full_name, gender, department, year_level, phone, student_id))
                        msg_success(f"Student {student_id} reactivated and updated!")
                    else:
                        msg_info("Operation cancelled.")
                else:
                    msg_error(f"Student ID '{student_id}' already exists.")
            else:
                cur.execute("""
                    INSERT INTO students (student_id, full_name, gender, department, year_level, phone, is_active)
                    VALUES (?, ?, ?, ?, ?, ?, 1)
                """, (student_id, full_name, gender, department, year_level, phone))
                msg_success(f"Student '{full_name}' ({student_id}) registered successfully!")
    except sqlite3.IntegrityError as e:
        msg_error(f"Database error: {e}")

    wait_for_back()


def view_students():
    with get_db() as conn:
        rows = conn.execute("""
            SELECT s.student_id, s.full_name, s.gender, s.department, s.year_level,
                   COALESCE(NULLIF(s.phone, ''), '-'),
                   COALESCE(r.block_name || ' / ' || r.room_number, 'Unassigned')
            FROM students s
            LEFT JOIN allocations a ON s.student_id = a.student_id AND a.status = 'Active'
            LEFT JOIN rooms r ON a.room_id = r.room_id
            WHERE s.is_active = 1
            ORDER BY s.student_id
        """).fetchall()

    headers = ["Student ID", "Full Name", "Gender", "Department", "Year", "Phone", "Current Room"]
    col_colors = {
        6: lambda v: Style.YELLOW if v == "Unassigned" else Style.GREEN
    }
    paginate_table("Main > Students > View All", "All Registered Students", headers, rows, col_colors=col_colors)


def search_student():
    print_header("Main > Students > Search", "Search Student by ID, Name, or Department")
    keyword = prompt_input("Enter search keyword")
    if keyword is None:
        return

    like_kw = f"%{keyword}%"
    with get_db() as conn:
        rows = conn.execute("""
            SELECT s.student_id, s.full_name, s.gender, s.department, s.year_level,
                   COALESCE(NULLIF(s.phone, ''), '-'),
                   COALESCE(r.block_name || ' / ' || r.room_number, 'Unassigned')
            FROM students s
            LEFT JOIN allocations a ON s.student_id = a.student_id AND a.status = 'Active'
            LEFT JOIN rooms r ON a.room_id = r.room_id
            WHERE s.is_active = 1
              AND (s.student_id LIKE ? OR s.full_name LIKE ? OR s.department LIKE ?)
            ORDER BY s.student_id
        """, (like_kw, like_kw, like_kw)).fetchall()

    headers = ["Student ID", "Full Name", "Gender", "Department", "Year", "Phone", "Current Room"]
    col_colors = {6: lambda v: Style.YELLOW if v == "Unassigned" else Style.GREEN}
    paginate_table("Main > Students > Search Results", f"Search Results for '{keyword}'", headers, rows, col_colors=col_colors)


def update_student():
    print_header("Main > Students > Update", "Update Student Information")
    student_id = prompt_input("Enter Student ID")
    if student_id is None:
        return
    student_id = student_id.upper()

    with get_db() as conn:
        cur = conn.cursor()
        student = cur.execute("""
            SELECT student_id, full_name, gender, department, year_level, phone
            FROM students
            WHERE student_id = ? AND is_active = 1
        """, (student_id,)).fetchone()

        if not student:
            msg_error("Student not found.")
            wait_for_back()
            return

        has_active_room = cur.execute("""
            SELECT 1 FROM allocations WHERE student_id = ? AND status = 'Active'
        """, (student_id,)).fetchone() is not None

        msg_info("Press [Enter] to keep current value, or [0] to cancel.\n")
        name = prompt_input("Full Name", required=False, default=student[1])
        if name is None:
            return

        if has_active_room:
            msg_warning("Gender locked because student currently has an Active room allocation.")
            gender = student[2]
        else:
            gender = prompt_gender(default=student[2])
            if gender is None:
                return

        department = prompt_input("Department", required=False, default=student[3])
        if department is None:
            return

        year_level = prompt_positive_int("Year Level", default=student[4])
        if year_level is None:
            return

        phone = prompt_input("Phone (enter '-' to clear)", required=False, default=student[5] or "")
        if phone is None:
            return
        if phone == "-":
            phone = ""

        cur.execute("""
            UPDATE students
            SET full_name = ?, gender = ?, department = ?, year_level = ?, phone = ?
            WHERE student_id = ?
        """, (name, gender, department, year_level, phone, student_id))

    msg_success("Student information updated successfully!")
    wait_for_back()


def delete_student():
    print_header("Main > Students > Delete", "Delete / Archive Student")
    student_id = prompt_input("Enter Student ID")
    if student_id is None:
        return
    student_id = student_id.upper()

    with get_db() as conn:
        cur = conn.cursor()
        student = cur.execute("""
            SELECT full_name FROM students WHERE student_id = ? AND is_active = 1
        """, (student_id,)).fetchone()

        if not student:
            msg_error("Student not found.")
            wait_for_back()
            return

        if cur.execute("SELECT 1 FROM allocations WHERE student_id = ? AND status = 'Active'", (student_id,)).fetchone():
            msg_error("Cannot delete: Student currently has an Active room. Vacate first.")
            wait_for_back()
            return

        has_history = cur.execute("SELECT 1 FROM allocations WHERE student_id = ?", (student_id,)).fetchone() is not None
        msg_info(f"Selected: {student[0]} ({student_id})")
        if has_history:
            msg_warning("Student has past allocation history; record will be archived to preserve history.")

        if prompt_confirm("Confirm deletion?"):
            if has_history:
                cur.execute("UPDATE students SET is_active = 0 WHERE student_id = ?", (student_id,))
                msg_success("Student archived successfully.")
            else:
                cur.execute("DELETE FROM students WHERE student_id = ?", (student_id,))
                msg_success("Student deleted permanently.")
        else:
            msg_info("Deletion cancelled.")

    wait_for_back()


# ==============================================================================
# 4. DORMITORY / ROOM MANAGEMENT
# ==============================================================================

def add_room():
    print_header("Main > Rooms > Add Room", "Add Dormitory Room")

    block_name = prompt_input("Block Name (e.g. Block A)")
    if block_name is None:
        return
    block_name = block_name.title()

    room_number = prompt_input("Room Number (e.g. 101)")
    if room_number is None:
        return
    room_number = room_number.upper()

    capacity = prompt_positive_int("Room Capacity (beds)")
    if capacity is None:
        return

    gender = prompt_gender()
    if gender is None:
        return

    try:
        with get_db() as conn:
            cur = conn.cursor()
            existing = cur.execute("""
                SELECT room_id, is_active FROM rooms
                WHERE block_name = ? AND room_number = ?
            """, (block_name, room_number)).fetchone()

            if existing:
                if existing[1] == 0:
                    cur.execute("""
                        UPDATE rooms SET capacity = ?, gender = ?, is_active = 1
                        WHERE room_id = ?
                    """, (capacity, gender, existing[0]))
                    msg_success(f"Archived room {block_name} - {room_number} reactivated!")
                else:
                    msg_error(f"Room {block_name} - {room_number} already exists.")
            else:
                cur.execute("""
                    INSERT INTO rooms (block_name, room_number, capacity, gender, is_active)
                    VALUES (?, ?, ?, ?, 1)
                """, (block_name, room_number, capacity, gender))
                msg_success(f"Room {block_name} - {room_number} added successfully!")
    except sqlite3.IntegrityError as e:
        msg_error(f"Database error: {e}")

    wait_for_back()


def view_rooms(only_available=False):
    with get_db() as conn:
        having_clause = "HAVING occupied < r.capacity" if only_available else ""
        rows = conn.execute(f"""
            SELECT
                r.room_id,
                r.block_name,
                r.room_number,
                r.gender,
                r.capacity,
                COUNT(a.allocation_id) AS occupied,
                r.capacity - COUNT(a.allocation_id) AS available,
                CASE WHEN COUNT(a.allocation_id) >= r.capacity THEN 'Full' ELSE 'Available' END AS state
            FROM rooms r
            LEFT JOIN allocations a
                ON r.room_id = a.room_id AND a.status = 'Active'
            WHERE r.is_active = 1
            GROUP BY r.room_id
            {having_clause}
            ORDER BY r.block_name, r.room_number
        """).fetchall()

    title = "Available Dormitory Rooms" if only_available else "All Dormitory Rooms"
    crumb = "Main > Rooms > Available" if only_available else "Main > Rooms > View All"
    headers = ["ID", "Block", "Room", "Gender", "Capacity", "Occupied", "Free", "Status"]
    col_colors = {7: lambda v: Style.RED if v == "Full" else Style.GREEN}
    paginate_table(crumb, title, headers, rows, col_colors=col_colors)


def _show_rooms_brief(conn):
    rooms = conn.execute("""
        SELECT r.room_id, r.block_name, r.room_number, r.gender,
               COUNT(a.allocation_id) || '/' || r.capacity
        FROM rooms r
        LEFT JOIN allocations a ON r.room_id = a.room_id AND a.status = 'Active'
        WHERE r.is_active = 1
        GROUP BY r.room_id
        ORDER BY r.block_name, r.room_number
        LIMIT 20
    """).fetchall()
    if not rooms:
        msg_warning("No rooms registered yet.")
        return False
    render_table(["ID", "Block", "Room", "Gender", "Occupied/Cap"], rooms)
    return True


def filter_rooms():
    print_header("Main > Rooms > Filter", "Filter Rooms by Block or Gender")
    keyword = prompt_input("Enter Block name or Gender (Male/Female)")
    if keyword is None:
        return

    like_kw = f"%{keyword}%"
    with get_db() as conn:
        rows = conn.execute("""
            SELECT
                r.room_id, r.block_name, r.room_number, r.gender, r.capacity,
                COUNT(a.allocation_id) AS occupied,
                r.capacity - COUNT(a.allocation_id) AS available,
                CASE WHEN COUNT(a.allocation_id) >= r.capacity THEN 'Full' ELSE 'Available' END
            FROM rooms r
            LEFT JOIN allocations a ON r.room_id = a.room_id AND a.status = 'Active'
            WHERE r.is_active = 1 AND (r.block_name LIKE ? OR r.gender LIKE ?)
            GROUP BY r.room_id
            ORDER BY r.block_name, r.room_number
        """, (like_kw, like_kw)).fetchall()

    headers = ["ID", "Block", "Room", "Gender", "Capacity", "Occupied", "Free", "Status"]
    col_colors = {7: lambda v: Style.RED if v == "Full" else Style.GREEN}
    paginate_table("Main > Rooms > Filter Results", f"Rooms matching '{keyword}'", headers, rows, col_colors=col_colors)


def view_room_occupants():
    print_header("Main > Rooms > Room Occupants", "View Students in a Specific Room")
    with get_db() as conn:
        if not _show_rooms_brief(conn):
            wait_for_back()
            return
    room_id = prompt_positive_int("Enter Room ID")
    if room_id is None:
        return

    with get_db() as conn:
        room = conn.execute("""
            SELECT block_name, room_number, gender, capacity
            FROM rooms WHERE room_id = ? AND is_active = 1
        """, (room_id,)).fetchone()

        if not room:
            msg_error("Room not found.")
            wait_for_back()
            return

        occupants = conn.execute("""
            SELECT s.student_id, s.full_name, s.department, s.year_level, a.allocation_date
            FROM allocations a
            JOIN students s ON a.student_id = s.student_id
            WHERE a.room_id = ? AND a.status = 'Active'
            ORDER BY s.full_name
        """, (room_id,)).fetchall()

    title = f"{room[0]} - Room {room[1]} ({room[2]}) | {len(occupants)}/{room[3]} Beds Occupied"
    headers = ["Student ID", "Full Name", "Department", "Year", "Allocated Date"]
    paginate_table("Main > Rooms > Occupants", title, headers, occupants)


def update_room():
    print_header("Main > Rooms > Update Room", "Update Room Capacity or Gender")
    with get_db() as conn:
        if not _show_rooms_brief(conn):
            wait_for_back()
            return
    room_id = prompt_positive_int("Enter Room ID")
    if room_id is None:
        return

    with get_db() as conn:
        cur = conn.cursor()
        room = cur.execute("""
            SELECT r.block_name, r.room_number, r.capacity, r.gender, COUNT(a.allocation_id)
            FROM rooms r
            LEFT JOIN allocations a ON r.room_id = a.room_id AND a.status = 'Active'
            WHERE r.room_id = ? AND r.is_active = 1
            GROUP BY r.room_id
        """, (room_id,)).fetchone()

        if not room:
            msg_error("Room not found.")
            wait_for_back()
            return

        occupied = room[4]
        msg_info(f"Room: {room[0]} - {room[1]} | Currently Occupied: {occupied}/{room[2]}")
        msg_info("Press [Enter] to keep current value, or [0] to cancel.\n")

        new_capacity = prompt_positive_int("New Capacity", default=room[2])
        if new_capacity is None:
            return
        if new_capacity < occupied:
            msg_error(f"Cannot set capacity to {new_capacity}: {occupied} beds are currently occupied.")
            wait_for_back()
            return

        if occupied > 0:
            msg_warning("Gender locked because room currently has active occupants.")
            new_gender = room[3]
        else:
            new_gender = prompt_gender(default=room[3])
            if new_gender is None:
                return

        cur.execute("""
            UPDATE rooms SET capacity = ?, gender = ? WHERE room_id = ?
        """, (new_capacity, new_gender, room_id))

    msg_success("Room updated successfully!")
    wait_for_back()


def delete_room():
    print_header("Main > Rooms > Delete Room", "Delete / Archive Room")
    with get_db() as conn:
        if not _show_rooms_brief(conn):
            wait_for_back()
            return
    room_id = prompt_positive_int("Enter Room ID")
    if room_id is None:
        return

    with get_db() as conn:
        cur = conn.cursor()
        room = cur.execute("""
            SELECT block_name, room_number FROM rooms WHERE room_id = ? AND is_active = 1
        """, (room_id,)).fetchone()

        if not room:
            msg_error("Room not found.")
            wait_for_back()
            return

        if cur.execute("SELECT 1 FROM allocations WHERE room_id = ? AND status = 'Active'", (room_id,)).fetchone():
            msg_error("Cannot delete: Room currently has allocated students.")
            wait_for_back()
            return

        has_history = cur.execute("SELECT 1 FROM allocations WHERE room_id = ?", (room_id,)).fetchone() is not None
        msg_info(f"Selected: {room[0]} - Room {room[1]}")
        if has_history:
            msg_warning("Room has past allocation history; it will be archived to preserve records.")

        if prompt_confirm("Confirm room deletion?"):
            if has_history:
                cur.execute("UPDATE rooms SET is_active = 0 WHERE room_id = ?", (room_id,))
                msg_success("Room archived successfully.")
            else:
                cur.execute("DELETE FROM rooms WHERE room_id = ?", (room_id,))
                msg_success("Room deleted permanently.")
        else:
            msg_info("Deletion cancelled.")

    wait_for_back()


# ==============================================================================
# 5. ALLOCATION, TRANSFER & VACATING
# ==============================================================================

def _pick_compatible_room(conn, gender, exclude_room_id=None):
    rooms = conn.execute("""
        SELECT r.room_id, r.block_name, r.room_number, r.capacity,
               COUNT(a.allocation_id) AS occupied,
               r.capacity - COUNT(a.allocation_id) AS free
        FROM rooms r
        LEFT JOIN allocations a ON r.room_id = a.room_id AND a.status = 'Active'
        WHERE r.is_active = 1 AND r.gender = ?
        GROUP BY r.room_id
        HAVING occupied < r.capacity
        ORDER BY r.block_name, r.room_number
    """, (gender,)).fetchall()

    if exclude_room_id is not None:
        rooms = [r for r in rooms if r[0] != exclude_room_id]

    if not rooms:
        msg_warning(f"No available {gender} rooms found.")
        return None

    print(ctext(f"\n  Available {gender} Rooms:", Style.BOLD + Style.CYAN))
    render_table(["Room ID", "Block", "Room", "Capacity", "Occupied", "Free Beds"], rooms)

    room_id = prompt_positive_int("Enter Room ID to assign")
    return room_id


def allocate_student():
    print_header("Main > Allocation > Allocate", "Allocate Student to Room")
    student_id = prompt_input("Enter Student ID")
    if student_id is None:
        return
    student_id = student_id.upper()

    with get_db() as conn:
        student = conn.execute("""
            SELECT full_name, gender FROM students WHERE student_id = ? AND is_active = 1
        """, (student_id,)).fetchone()
        if not student:
            msg_error("Student not found. Register the student first.")
            room_id = -1
        elif conn.execute("SELECT 1 FROM allocations WHERE student_id = ? AND status = 'Active'", (student_id,)).fetchone():
            msg_error("This student already has an Active room allocation.")
            room_id = -1
        else:
            msg_info(f"Student: {student[0]} | Gender: {student[1]}")
            room_id = _pick_compatible_room(conn, student[1])

    if room_id is None:
        return
    if room_id == -1:
        wait_for_back()
        return

    with get_db(immediate=True) as conn:
        cur = conn.cursor()
        room = cur.execute("""
            SELECT r.capacity, r.gender, COUNT(a.allocation_id), r.block_name, r.room_number
            FROM rooms r
            LEFT JOIN allocations a ON r.room_id = a.room_id AND a.status = 'Active'
            WHERE r.room_id = ? AND r.is_active = 1
            GROUP BY r.room_id
        """, (room_id,)).fetchone()

        if not room:
            msg_error("Room not found.")
        elif room[1] != student[1]:
            msg_error("Gender mismatch: Room gender does not match student gender.")
        elif room[2] >= room[0]:
            msg_error("Selected room is already full.")
        elif cur.execute("SELECT 1 FROM allocations WHERE student_id = ? AND status = 'Active'", (student_id,)).fetchone():
            msg_error("This student already has an Active room allocation.")
        else:
            now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            cur.execute("""
                INSERT INTO allocations (student_id, room_id, allocation_date, status)
                VALUES (?, ?, ?, 'Active')
            """, (student_id, room_id, now_str))
            msg_success(f"{student[0]} allocated to {room[3]} - Room {room[4]} on {now_str}!")

    wait_for_back()


def transfer_room():
    print_header("Main > Allocation > Transfer", "Transfer Student to Another Room")
    student_id = prompt_input("Enter Student ID")
    if student_id is None:
        return
    student_id = student_id.upper()

    with get_db() as conn:
        current = conn.execute("""
            SELECT a.allocation_id, s.full_name, s.gender, r.room_id, r.block_name, r.room_number
            FROM allocations a
            JOIN students s ON a.student_id = s.student_id
            JOIN rooms r ON a.room_id = r.room_id
            WHERE a.student_id = ? AND a.status = 'Active'
        """, (student_id,)).fetchone()

        if not current:
            msg_error("No active room allocation found for this student.")
            new_room_id = -1
        else:
            alloc_id, full_name, gender, old_room_id, old_block, old_num = current
            msg_info(f"Student: {full_name} | Current Room: {old_block} - {old_num}")
            new_room_id = _pick_compatible_room(conn, gender, exclude_room_id=old_room_id)

    if new_room_id is None:
        return
    if new_room_id == -1:
        wait_for_back()
        return

    with get_db(immediate=True) as conn:
        cur = conn.cursor()
        target = cur.execute("""
            SELECT r.capacity, r.gender, COUNT(a.allocation_id), r.block_name, r.room_number
            FROM rooms r
            LEFT JOIN allocations a ON r.room_id = a.room_id AND a.status = 'Active'
            WHERE r.room_id = ? AND r.is_active = 1
            GROUP BY r.room_id
        """, (new_room_id,)).fetchone()

        if not target:
            msg_error("Target room not found.")
        elif target[1] != gender:
            msg_error("Gender mismatch with target room.")
        elif target[2] >= target[0]:
            msg_error("Target room is already full.")
        else:
            now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            cur.execute("""
                UPDATE allocations SET status = 'Vacated', vacated_date = ?
                WHERE allocation_id = ? AND status = 'Active'
            """, (now_str, alloc_id))
            cur.execute("""
                INSERT INTO allocations (student_id, room_id, allocation_date, status)
                VALUES (?, ?, ?, 'Active')
            """, (student_id, new_room_id, now_str))
            msg_success(f"Transferred {full_name} from {old_block}-{old_num} to {target[3]}-{target[4]}!")

    wait_for_back()


def vacate_room():
    print_header("Main > Allocation > Vacate", "Vacate Dormitory Room")
    student_id = prompt_input("Enter Student ID")
    if student_id is None:
        return
    student_id = student_id.upper()

    with get_db() as conn:
        cur = conn.cursor()
        alloc = cur.execute("""
            SELECT a.allocation_id, s.full_name, r.block_name, r.room_number
            FROM allocations a
            JOIN students s ON a.student_id = s.student_id
            JOIN rooms r ON a.room_id = r.room_id
            WHERE a.student_id = ? AND a.status = 'Active'
        """, (student_id,)).fetchone()

        if not alloc:
            msg_error("No active room allocation found for this student.")
            wait_for_back()
            return

        msg_info(f"Student: {alloc[1]} | Room: {alloc[2]} - {alloc[3]}")
        if prompt_confirm("Confirm room vacation?"):
            now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            cur.execute("""
                UPDATE allocations SET status = 'Vacated', vacated_date = ?
                WHERE allocation_id = ?
            """, (now_str, alloc[0]))
            msg_success(f"Room vacated successfully on {now_str}.")
        else:
            msg_info("Operation cancelled.")

    wait_for_back()


def view_allocations():
    with get_db() as conn:
        rows = conn.execute("""
            SELECT a.allocation_id, s.student_id, s.full_name,
                   r.block_name || ' - ' || r.room_number,
                   a.allocation_date,
                   COALESCE(a.vacated_date, '-'),
                   a.status
            FROM allocations a
            JOIN students s ON a.student_id = s.student_id
            JOIN rooms r ON a.room_id = r.room_id
            ORDER BY a.allocation_id DESC
        """).fetchall()

    headers = ["Alloc ID", "Student ID", "Student Name", "Room", "Allocated Date", "Vacated Date", "Status"]
    col_colors = {6: lambda v: Style.GREEN if v == "Active" else Style.YELLOW}
    paginate_table("Main > Allocation > History", "All Allocation Records", headers, rows, col_colors=col_colors)


def search_allocation():
    print_header("Main > Allocation > Search", "Search Student Allocation History")
    student_id = prompt_input("Enter Student ID")
    if student_id is None:
        return
    student_id = student_id.upper()

    with get_db() as conn:
        rows = conn.execute("""
            SELECT a.allocation_id, s.full_name,
                   r.block_name || ' - ' || r.room_number,
                   a.allocation_date,
                   COALESCE(a.vacated_date, '-'),
                   a.status
            FROM allocations a
            JOIN students s ON a.student_id = s.student_id
            JOIN rooms r ON a.room_id = r.room_id
            WHERE a.student_id = ?
            ORDER BY a.allocation_id DESC
        """, (student_id,)).fetchall()

    headers = ["Alloc ID", "Student Name", "Room", "Allocated Date", "Vacated Date", "Status"]
    col_colors = {5: lambda v: Style.GREEN if v == "Active" else Style.YELLOW}
    paginate_table("Main > Allocation > Search Results", f"Allocation History: {student_id}", headers, rows, col_colors=col_colors)


# ==============================================================================
# 6. REPORTS & CSV EXPORT
# ==============================================================================

def system_report():
    print_header("Main > Reports > System Summary", "Dormitory System Report")

    with get_db() as conn:
        total_students = conn.execute("SELECT COUNT(*) FROM students WHERE is_active = 1").fetchone()[0]
        total_rooms = conn.execute("SELECT COUNT(*) FROM rooms WHERE is_active = 1").fetchone()[0]
        total_capacity = conn.execute("SELECT COALESCE(SUM(capacity), 0) FROM rooms WHERE is_active = 1").fetchone()[0]
        occupied_beds = conn.execute("SELECT COUNT(*) FROM allocations WHERE status = 'Active'").fetchone()[0]
        vacated_records = conn.execute("SELECT COUNT(*) FROM allocations WHERE status = 'Vacated'").fetchone()[0]

        by_gender = conn.execute("""
            SELECT r.gender,
                   COUNT(DISTINCT r.room_id),
                   COALESCE(SUM(r.capacity), 0),
                   (SELECT COUNT(*) FROM allocations a
                    JOIN rooms r2 ON a.room_id = r2.room_id
                    WHERE a.status = 'Active' AND r2.gender = r.gender AND r2.is_active = 1)
            FROM rooms r
            WHERE r.is_active = 1
            GROUP BY r.gender
        """).fetchall()

        by_block = conn.execute("""
            SELECT r.block_name, r.gender, COUNT(DISTINCT r.room_id),
                   SUM(r.capacity),
                   COALESCE(SUM(occ.cnt), 0)
            FROM rooms r
            LEFT JOIN (
                SELECT room_id, COUNT(*) AS cnt FROM allocations WHERE status = 'Active' GROUP BY room_id
            ) occ ON r.room_id = occ.room_id
            WHERE r.is_active = 1
            GROUP BY r.block_name, r.gender
            ORDER BY r.block_name
        """).fetchall()

    available_beds = total_capacity - occupied_beds
    summary_rows = [
        ["Active Registered Students", total_students],
        ["Active Dormitory Rooms", total_rooms],
        ["Total Bed Capacity", total_capacity],
        ["Occupied Beds", occupied_beds],
        ["Available Beds", available_beds],
        ["Historical Vacated Records", vacated_records],
    ]
    render_table(["Metric", "Count"], summary_rows)

    if by_gender:
        print(ctext("\n  ▸ Capacity by Gender", Style.BOLD + Style.CYAN))
        gender_rows = [[g, rms, cap, occ, cap - occ] for g, rms, cap, occ in by_gender]
        render_table(["Gender", "Rooms", "Total Beds", "Occupied", "Available"], gender_rows)

    if by_block:
        print(ctext("\n  ▸ Capacity by Block", Style.BOLD + Style.CYAN))
        block_rows = [[b, g, rms, cap, occ, cap - occ] for b, g, rms, cap, occ in by_block]
        render_table(["Block", "Gender", "Rooms", "Total Beds", "Occupied", "Available"], block_rows)

    wait_for_back()


def export_csv():
    print_header("Main > Reports > Export CSV", "Export Data to CSV Files")
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    files_created = []

    with get_db() as conn:
        datasets = [
            (
                f"students_{timestamp}.csv",
                ["student_id", "full_name", "gender", "department", "year_level", "phone"],
                "SELECT student_id, full_name, gender, department, year_level, phone FROM students WHERE is_active = 1"
            ),
            (
                f"rooms_{timestamp}.csv",
                ["room_id", "block_name", "room_number", "capacity", "gender"],
                "SELECT room_id, block_name, room_number, capacity, gender FROM rooms WHERE is_active = 1"
            ),
            (
                f"allocations_{timestamp}.csv",
                ["allocation_id", "student_id", "room_id", "allocation_date", "vacated_date", "status"],
                "SELECT allocation_id, student_id, room_id, allocation_date, vacated_date, status FROM allocations"
            ),
        ]

        out_dir = os.path.dirname(os.path.abspath(DB_NAME))
        for filename, headers, query in datasets:
            filepath = os.path.join(out_dir, filename)
            rows = conn.execute(query).fetchall()
            with open(filepath, "w", newline="", encoding="utf-8") as f:
                writer = csv.writer(f)
                writer.writerow(headers)
                writer.writerows(rows)
            files_created.append((filepath, len(rows)))

    render_table(["CSV File", "Rows Exported"], files_created, max_col_width=52)
    msg_success("All data exported successfully!")
    wait_for_back()


def backup_database():
    print_header("Main > Reports > Backup Database", "Create Database Backup")
    if not os.path.exists(DB_NAME):
        msg_error("Database file not found yet.")
        wait_for_back()
        return

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    out_dir = os.path.dirname(os.path.abspath(DB_NAME))
    backup_path = os.path.join(out_dir, f"dormitory_backup_{timestamp}.db")
    shutil.copy2(DB_NAME, backup_path)
    msg_success(f"Backup created: {backup_path}")
    wait_for_back()


def bulk_vacate_all():
    print_header("Main > Allocation > End-of-Year Vacate", "Bulk Vacate All Active Rooms")
    with get_db() as conn:
        active_count = conn.execute("SELECT COUNT(*) FROM allocations WHERE status = 'Active'").fetchone()[0]

    if active_count == 0:
        msg_warning("There are currently 0 active allocations.")
        wait_for_back()
        return

    msg_warning(f"This will mark ALL {active_count} active student allocations as 'Vacated'.")
    if not prompt_confirm("Are you sure you want to continue?"):
        msg_info("Operation cancelled.")
        wait_for_back()
        return

    confirm_text = prompt_input("Type 'VACATE ALL' to confirm", required=False)
    if confirm_text != "VACATE ALL":
        msg_info("Confirmation did not match. Operation cancelled.")
        wait_for_back()
        return

    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with get_db(immediate=True) as conn:
        conn.execute("""
            UPDATE allocations SET status = 'Vacated', vacated_date = ?
            WHERE status = 'Active'
        """, (now_str,))

    msg_success(f"All {active_count} active allocations vacated on {now_str}!")
    wait_for_back()


# ==============================================================================
# 7. TELEBIRR-STYLE MENUS
# ==============================================================================

def run_submenu(breadcrumb, title, options):
    """
    Generic Telebirr-style submenu loop.
    options: list of (key, label, handler_callable)
    """
    handlers = {k: fn for k, _, fn in options}
    while True:
        print_header(breadcrumb, title)
        for key, label, _ in options:
            print(f"  {ctext(f'[{key}]', Style.YELLOW + Style.BOLD)} {label}")
        print(f"  {ctext('[0]', Style.RED + Style.BOLD)} Back to Main Menu")
        print(ctext("  " + "─" * 62, Style.DIM))

        choice = safe_input("  Enter choice: ", Style.CYAN).strip()
        if choice == "0":
            return
        elif choice in handlers:
            handlers[choice]()
        else:
            msg_error("Invalid choice. Please try again.")
            wait_for_back("Press [Enter] to continue...")


def student_menu():
    run_submenu(
        "Main > Student Management",
        "Student Management",
        [
            ("1", "Register New Student", add_student),
            ("2", "View All Students", view_students),
            ("3", "Search Student (ID / Name / Dept)", search_student),
            ("4", "Update Student", update_student),
            ("5", "Delete / Archive Student", delete_student),
        ],
    )


def room_menu():
    run_submenu(
        "Main > Room Management",
        "Dormitory Room Management",
        [
            ("1", "Add Dormitory Room", add_room),
            ("2", "View All Rooms", lambda: view_rooms(only_available=False)),
            ("3", "View Available Rooms Only", lambda: view_rooms(only_available=True)),
            ("4", "Filter Rooms (Block / Gender)", filter_rooms),
            ("5", "View Room Occupants", view_room_occupants),
            ("6", "Update Room", update_room),
            ("7", "Delete / Archive Room", delete_room),
        ],
    )


def allocation_menu():
    run_submenu(
        "Main > Allocation & Transfer",
        "Room Allocation & Transfer",
        [
            ("1", "Allocate Student to Room", allocate_student),
            ("2", "Transfer Student Room", transfer_room),
            ("3", "Vacate Room", vacate_room),
            ("4", "View All Allocation Records", view_allocations),
            ("5", "Search Student Allocation History", search_allocation),
            ("6", "End-of-Year Bulk Vacate All", bulk_vacate_all),
        ],
    )


def report_menu():
    run_submenu(
        "Main > Reports & Export",
        "Reports & Data Export",
        [
            ("1", "View System Summary Report", system_report),
            ("2", "Export Data to CSV", export_csv),
            ("3", "Backup Database File", backup_database),
        ],
    )


def main_menu():
    create_tables()

    main_options = {
        "1": student_menu,
        "2": room_menu,
        "3": allocation_menu,
        "4": report_menu,
    }

    while True:
        print_header("Main Menu", "Select a Service")
        print(f"  {ctext('[1]', Style.YELLOW + Style.BOLD)} Student Management       {ctext('(Register, View, Search, Update, Delete)', Style.DIM)}")
        print(f"  {ctext('[2]', Style.YELLOW + Style.BOLD)} Room Management          {ctext('(Add, View, Occupants, Update, Delete)', Style.DIM)}")
        print(f"  {ctext('[3]', Style.YELLOW + Style.BOLD)} Allocation & Transfer    {ctext('(Allocate, Transfer, Vacate, History)', Style.DIM)}")
        print(f"  {ctext('[4]', Style.YELLOW + Style.BOLD)} Reports & CSV Export     {ctext('(Block/Gender Summary, Export CSV)', Style.DIM)}")
        print(f"  {ctext('[0]', Style.RED + Style.BOLD)} Exit System")
        print(ctext("  " + "─" * 62, Style.DIM))

        choice = safe_input("  Enter your choice: ", Style.CYAN).strip()

        if choice == "0":
            print_header("Goodbye", "Session Closed")
            msg_success("Thank you for using the University Dormitory Management System!")
            break
        elif choice in main_options:
            main_options[choice]()
        else:
            msg_error("Invalid choice. Please select 1-4 or 0 to exit.")
            wait_for_back("Press [Enter] to continue...")


# ==============================================================================
# 8. ENTRY POINT
# ==============================================================================

if __name__ == "__main__":
    main_menu()
