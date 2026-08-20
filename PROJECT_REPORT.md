# 📄 Project Technical Report: Movie Ticket Booking System

**Project Title:** Python Movie Ticket Booking System  
**Domain:** Software Engineering / Python OOP & Data Structures  
**Technology Stack:** Python 3.x Standard Library (OOP, Custom Exceptions, JSON Persistence, Unittest)  

---

## 1. Problem Understanding & Requirements

The goal of this project is to construct a robust, seat-aware cinema ticket booking application capable of managing movies, showtimes, customer reservations, and cancellations.

### Core Functional Requirements
1. **Seat-Aware Allocation**: Each movie screening must maintain its own seat map, ensuring that reserving seat `A10` for `7PM` does not reserve `A10` for `9PM`.
2. **Double-Booking Prevention**: The system must enforce lock checking to reject duplicate booking attempts for the same seat and showtime.
3. **Command & Menu Interaction**: Support both fast string command execution (e.g. `BOOK M01 7PM A10`) and a guided step-by-step interactive menu.
4. **State Persistence**: All bookings, shows, and seating states must persist across application restarts using JSON storage.
5. **Validation & Exception Handling**: Domain-specific custom exceptions must capture invalid inputs (bad movie IDs, invalid seat formats like `Z99`, booking taken seats) gracefully without crashing.

---

## 2. Technical Approach & Design Architecture

The project adheres to **Clean Architecture** principles, enforcing strict separation of concerns across 5 core modules:

```text
  [ CLI Controller (cli.py / main.py) ]
                    │
                    ▼
     [ Business Service (booking_service.py) ]
                    │
         ┌──────────┴──────────┐
         ▼                     ▼
[ Domain Models (models.py) ]  [ Storage Manager (storage.py) ]
[ Custom Exceptions (exceptions.py) ]  [ JSON File (data/data.json) ]
```

### Key Modules & Responsibilities
- **`models.py`**: Contains `Movie`, `Seat`, `Show`, `Customer`, and `Booking` classes with `to_dict()` and `from_dict()` methods for object serialization.
- **`booking_service.py`**: Encapsulates business logic, maintaining in-memory lookup dictionaries (`movies`, `shows`, `bookings`) and enforcing double-booking validation rules.
- **`storage.py`**: Handles loading and saving data to `data/data.json`.
- **`exceptions.py`**: Defines custom domain exception hierarchy (`MovieNotFoundException`, `SeatAlreadyBookedException`, etc.).
- **`cli.py`**: Implements command token parsing (`BOOK`, `CANCEL`, `MOVIES`, `SHOWS`, `SEATS`) and interactive menu loops.

---

## 3. Key Design Decisions & Technical Trade-offs

1. **Dictionary-Based Lookup (`O(1)` Complexity)**:
   - *Decision*: Map seats within a show using a dictionary (`{'A10': SeatObject}`).
   - *Rationale*: Allows $O(1)$ constant time lookup for verifying seat availability during booking requests.

2. **Isolated Show Seating Grids**:
   - *Decision*: Instantiate a new grid of `Seat` objects inside every `Show` instance.
   - *Rationale*: Completely decouples seat allocations across different showtimes for the same movie.

3. **Custom Domain Exceptions vs Generic Errors**:
   - *Decision*: Subclass Python's built-in `Exception` class to build `MovieBookingException`.
   - *Rationale*: Allows the CLI layer to catch domain errors cleanly (`except MovieBookingException as e`) and display human-friendly rejection messages without leaking stack trace details to the user.

4. **JSON Serialization Pattern**:
   - *Decision*: Implement explicit `to_dict()` and `from_dict()` methods on models.
   - *Rationale*: Avoids standard library restrictions with complex object graphs and guarantees human-readable, cleanly formatted JSON data files.

---

## 4. Challenges Encountered & Solutions

| Challenge | Cause | Solution Implemented |
|---|---|---|
| **Terminal Encoding Crash** | Emojis in print statements caused `UnicodeEncodeError` on legacy Windows CP1252 character maps. | Reconfigured `sys.stdout` encoding to UTF-8 and replaced emoji glyphs with cross-platform standard text tags (`[CONFIRMED]`, `[REJECTED]`, `[ERROR]`). |
| **State Disconnect After Reload** | Restoring nested JSON dictionaries into memory lost object identity and method references. | Created explicit `@classmethod from_dict()` factories in `models.py` to reconstruct full OOP class instances upon startup. |
| **Case Sensitivity in Commands** | User entering `book m01 7pm a10` failing due to string mismatch. | Added automatic upper-casing (`str.upper()`) on all movie IDs, showtimes, seat IDs, and command tokens. |

---

## 5. Testing & Validation Strategy

The system was validated using Python's `unittest` framework (`test_booking_system.py`). All 6 automated test cases passed in `0.004s`:

1. **`test_successful_booking`**: Passed. Verified correct seat state mutation and booking record generation.
2. **`test_double_booking_prevention`**: Passed. Verified `SeatAlreadyBookedException` raised when requesting occupied seats.
3. **`test_invalid_movie_or_show`**: Passed. Verified appropriate exceptions raised for bad movie/show IDs.
4. **`test_invalid_seat_id`**: Passed. Verified boundary seat `Z99` correctly triggers `SeatNotFoundException`.
5. **`test_cancellation_and_rebooking`**: Passed. Verified cancelling frees the seat for immediate re-booking by another customer.
6. **`test_json_persistence_reload`**: Passed. Verified application state survives data serialization and file reload.

---

## 6. Future Scope & Conclusion

### Conclusion
The Python Movie Ticket Booking System successfully delivers a robust, modular, and maintainable application. The combination of OOP design, custom error handling, fast command parsing, and persistent storage provides a complete foundation for cinema reservation workflows.

### Recommended Next Steps
1. **Dynamic Pricing Engine**: Implement tiered pricing based on seat row position (e.g., Row A-B Standard, Row C-E VIP).
2. **Database Migration**: Upgrade storage manager to use SQLite or PostgreSQL for relational integrity.
3. **REST API & Web UI**: Wrap `BookingService` in a FastAPI/Flask server to power a web or mobile front-end.
