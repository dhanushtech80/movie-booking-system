# 🎬 Movie Ticket Booking System

A modular, OOP-based Python command-line application for managing movie showtimes, seat reservations, ticket cancellations, and persistent JSON storage.

Built using **Python Standard Library only** (Zero external dependencies).

---

## 📌 Problem Statement

In cinema hall management, booking systems must ensure that:
1. Seats are reserved dynamically for specific showtimes without race conditions or double-bookings.
2. Seat allocations for one showtime (e.g., 7PM) remain completely independent of seat allocations for another showtime (e.g., 9PM).
3. Invalid requests (e.g., non-existent movies, invalid seats like `Z99`, or double-booking taken seats) are caught gracefully with user-friendly error messages.
4. Booking state persists reliably across system restarts.

This project implements an end-to-end solution with clean OOP architecture, custom exceptions, a command-style parser, an interactive menu, and JSON file persistence.

---

## ✨ Features

- **Seat-Aware Booking Engine**: Renders real-time 5x10 visual ASCII seat grids (`[ A1 ]` to `[ E10 ]`) and prevents double-booking.
- **Ticket Cancellation & Seat Release**: Cancelling a booking instantly releases the seat for future customers.
- **Dual Interface Modes**:
  - **Command Parser Mode**: Execute single-line commands like `BOOK M01 7PM A10` or `CANCEL M01 7PM A10`.
  - **Interactive Menu Mode**: Step-by-step numbered options for guided navigation.
- **JSON Data Persistence**: System state (`movies`, `shows`, `seats`, `bookings`) automatically saves to `data/data.json` and restores upon restart.
- **Robust Exception Handling**: Custom domain exception hierarchy prevents crashes on invalid inputs.
- **Zero External Dependencies**: Runs out-of-the-box on standard Python 3.x.

---

## 📁 Project Structure

```text
movie_booking_system/
│
├── data/
│   └── data.json              # Persistent JSON database (auto-created)
│
├── models.py                  # Domain OOP models (Movie, Seat, Show, Customer, Booking)
├── booking_service.py         # Business logic layer & double-booking prevention rules
├── storage.py                 # JSON serialization & persistence manager
├── exceptions.py              # Custom domain exception hierarchy
├── cli.py                     # Command line controller & REPL command parser
├── main.py                    # Application entry point
├── test_booking_system.py     # Automated unit test suite (6 test cases)
├── README.md                  # Complete documentation & usage guide
└── PROJECT_REPORT.md          # College / Internship project technical report
```

---

## 🚀 Setup & Installation

### Prerequisites
- Python 3.8 or higher installed on your machine.

### Running the Application

1. Open your terminal / command prompt and navigate to the project directory:
   ```bash
   cd movie_booking_system
   ```

2. Launch the main application:
   ```bash
   python main.py
   ```

---

## 💻 Usage & Direct Commands

When the application starts, you can enter direct commands or type `MENU` for guided mode:

| Command | Description | Example |
| :--- | :--- | :--- |
| `MOVIES` | Lists all available movies | `MOVIES` |
| `SHOWS <MOVIE_ID>` | Shows all showtimes for a movie | `SHOWS M01` |
| `SEATS <MOVIE_ID> <SHOW_TIME>` | Displays ASCII seat grid map | `SEATS M01 7PM` |
| `BOOK <MOVIE_ID> <SHOW_TIME> <SEAT_ID>` | Reserves a seat for a showtime | `BOOK M01 7PM A10` |
| `CANCEL <MOVIE_ID> <SHOW_TIME> <SEAT_ID>` | Cancels a booking and releases seat | `CANCEL M01 7PM A10` |
| `BOOKINGS` | Displays all booking audit records | `BOOKINGS` |
| `MENU` | Opens step-by-step interactive menu | `MENU` |
| `HELP` | Prints the command cheatsheet | `HELP` |
| `EXIT` | Saves state to JSON and exits app | `EXIT` |

---

## 🧪 Automated Testing

The project includes an automated unit test suite (`test_booking_system.py`) covering 6 test cases (normal, duplicate, invalid inputs, boundary conditions, cancellation, and persistence):

```bash
python -m unittest test_booking_system.py
```

### Test Cases Summary

| # | Test Name | Category | Description |
|---|---|---|---|
| **1** | `test_successful_booking` | Normal | Verifies successful seat reservation and booking creation. |
| **2** | `test_double_booking_prevention` | Duplicate | Verifies `SeatAlreadyBookedException` is raised when booking a taken seat. |
| **3** | `test_invalid_movie_or_show` | Invalid Input | Verifies `MovieNotFoundException` & `ShowNotFoundException` on bad IDs/times. |
| **4** | `test_invalid_seat_id` | Boundary | Verifies `SeatNotFoundException` when requesting non-existent seat `Z99`. |
| **5** | `test_cancellation_and_rebooking` | Cancellation | Verifies ticket cancellation frees seat for immediate re-booking. |
| **6** | `test_json_persistence_reload` | Persistence | Verifies system state survives save and reload from JSON storage. |

---

## ⚠️ Limitations & Future Improvements

### Current Limitations
- **Single-User CLI**: Designed for single-terminal console operation.
- **Simple Authentication**: Default customer ID (`C01`) is assigned automatically in command mode.

### Future Scope / Improvements
1. **Multi-screen Support & Dynamic Grids**: Configurable row/column counts per screen (e.g. IMAX 15x20).
2. **Pricing & Payment Gateway Integration**: Categorized seating tiers (VIP, Premium, Normal) with simulated payment processing.
3. **Database Integration**: Migrate from local JSON files to SQLite/PostgreSQL for scalable multi-user transactions.
4. **Web Frontend**: Build a modern web interface using Flask/FastAPI and React.
