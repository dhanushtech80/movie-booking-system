"""
models.py
Domain data models for Movie Ticket Booking System.
Includes OOP models for Movie, Seat, Show, Customer, and Booking.
"""

from typing import Dict, List, Optional
from datetime import datetime


class Movie:
    """Represents a movie available in the theater system."""

    def __init__(self, movie_id: str, title: str, genre: str, duration_mins: int):
        self.movie_id = movie_id.upper()
        self.title = title
        self.genre = genre
        self.duration_mins = duration_mins

    def to_dict(self) -> dict:
        """Serialize Movie instance to dictionary for JSON storage."""
        return {
            "movie_id": self.movie_id,
            "title": self.title,
            "genre": self.genre,
            "duration_mins": self.duration_mins,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Movie":
        """Reconstruct Movie instance from serialized dictionary."""
        return cls(
            movie_id=data["movie_id"],
            title=data["title"],
            genre=data["genre"],
            duration_mins=data["duration_mins"],
        )

    def __repr__(self) -> str:
        return f"<Movie {self.movie_id}: {self.title} ({self.genre}) - {self.duration_mins} mins>"


class Seat:
    """Represents an individual seat in a theater screen for a specific show."""

    def __init__(
        self,
        seat_id: str,
        row: str,
        number: int,
        is_booked: bool = False,
        customer_id: Optional[str] = None,
    ):
        self.seat_id = seat_id.upper()
        self.row = row.upper()
        self.number = number
        self.is_booked = is_booked
        self.customer_id = customer_id

    def book(self, customer_id: str) -> None:
        """Reserve this seat for a customer."""
        self.is_booked = True
        self.customer_id = customer_id

    def cancel(self) -> None:
        """Release this seat booking."""
        self.is_booked = False
        self.customer_id = None

    def to_dict(self) -> dict:
        """Serialize Seat instance to dictionary for JSON storage."""
        return {
            "seat_id": self.seat_id,
            "row": self.row,
            "number": self.number,
            "is_booked": self.is_booked,
            "customer_id": self.customer_id,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Seat":
        """Reconstruct Seat instance from serialized dictionary."""
        return cls(
            seat_id=data["seat_id"],
            row=data["row"],
            number=data["number"],
            is_booked=data["is_booked"],
            customer_id=data.get("customer_id"),
        )

    def __repr__(self) -> str:
        status = "BOOKED" if self.is_booked else "AVAILABLE"
        return f"<Seat {self.seat_id} ({status})>"


class Show:
    """
    Represents a movie screening at a specific time and screen,
    possessing its own isolated grid layout of seats.
    """

    def __init__(
        self,
        show_id: str,
        movie_id: str,
        show_time: str,
        screen_name: str = "Screen 1",
        seats: Optional[Dict[str, Seat]] = None,
    ):
        self.show_id = show_id.upper()
        self.movie_id = movie_id.upper()
        self.show_time = show_time.upper()
        self.screen_name = screen_name
        # Map of seat_id (e.g., 'A10') -> Seat object
        self.seats: Dict[str, Seat] = seats if seats is not None else self._generate_default_seats()

    @staticmethod
    def _generate_default_seats(rows: tuple = ("A", "B", "C", "D", "E"), seats_per_row: int = 10) -> Dict[str, Seat]:
        """Generates a default 5x10 grid layout (A1 to E10)."""
        seats = {}
        for row in rows:
            for num in range(1, seats_per_row + 1):
                seat_id = f"{row}{num}"
                seats[seat_id] = Seat(seat_id=seat_id, row=row, number=num)
        return seats

    def get_available_seats(self) -> List[Seat]:
        """Returns a list of all currently available seats for this show."""
        return [seat for seat in self.seats.values() if not seat.is_booked]

    def get_seat(self, seat_id: str) -> Optional[Seat]:
        """Retrieves a Seat instance by seat_id (case-insensitive)."""
        return self.seats.get(seat_id.upper())

    def display_seat_matrix(self) -> str:
        """
        Renders a visual ASCII seat grid representation.
        Available seats show as Green '[ A1 ]', booked seats show as Red '[ XX ]'.
        """
        # ANSI color codes
        RESET = "\033[0m"
        BOLD = "\033[1m"
        GREEN = "\033[92m"
        RED = "\033[91m"
        CYAN = "\033[96m"

        lines = [f"\n{BOLD}{CYAN}=== SEAT MAP FOR {self.show_time} ({self.screen_name}) ==={RESET}"]
        lines.append("        [ SCREEN IS THIS WAY ]        ")
        lines.append("--------------------------------------")

        # Group seats by row
        rows: Dict[str, List[Seat]] = {}
        for seat in self.seats.values():
            rows.setdefault(seat.row, []).append(seat)

        for row_letter in sorted(rows.keys()):
            row_str = f"{BOLD}Row {row_letter}:{RESET} "
            row_seats = sorted(rows[row_letter], key=lambda s: s.number)
            for s in row_seats:
                if s.is_booked:
                    row_str += f"{RED}[ XX ]{RESET} "
                else:
                    row_str += f"{GREEN}[{s.seat_id:>4}]{RESET} "
            lines.append(row_str)

        lines.append("--------------------------------------")
        lines.append(f"Legend: {GREEN}[ A10 ]{RESET} = Available, {RED}[ XX ]{RESET} = Booked\n")
        return "\n".join(lines)

    def to_dict(self) -> dict:
        """Serialize Show instance to dictionary for JSON storage."""
        return {
            "show_id": self.show_id,
            "movie_id": self.movie_id,
            "show_time": self.show_time,
            "screen_name": self.screen_name,
            "seats": {seat_id: seat.to_dict() for seat_id, seat in self.seats.items()},
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Show":
        """Reconstruct Show instance from serialized dictionary."""
        seats = {seat_id: Seat.from_dict(s_data) for seat_id, s_data in data["seats"].items()}
        return cls(
            show_id=data["show_id"],
            movie_id=data["movie_id"],
            show_time=data["show_time"],
            screen_name=data.get("screen_name", "Screen 1"),
            seats=seats,
        )

    def __repr__(self) -> str:
        available_count = len(self.get_available_seats())
        total_count = len(self.seats)
        return f"<Show {self.show_id}: Movie {self.movie_id} at {self.show_time} ({available_count}/{total_count} seats left)>"


class Customer:
    """Represents a customer using the booking system."""

    def __init__(self, customer_id: str, name: str, email: str):
        self.customer_id = customer_id.upper()
        self.name = name
        self.email = email

    def to_dict(self) -> dict:
        return {
            "customer_id": self.customer_id,
            "name": self.name,
            "email": self.email,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Customer":
        return cls(
            customer_id=data["customer_id"],
            name=data["name"],
            email=data["email"],
        )

    def __repr__(self) -> str:
        return f"<Customer {self.customer_id}: {self.name}>"


class Booking:
    """Represents a ticket booking transaction record."""

    def __init__(
        self,
        booking_id: str,
        customer_id: str,
        movie_id: str,
        show_time: str,
        seat_id: str,
        status: str = "CONFIRMED",
        timestamp: Optional[str] = None,
    ):
        self.booking_id = booking_id.upper()
        self.customer_id = customer_id.upper()
        self.movie_id = movie_id.upper()
        self.show_time = show_time.upper()
        self.seat_id = seat_id.upper()
        self.status = status.upper()  # "CONFIRMED" or "CANCELLED"
        self.timestamp = timestamp or datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    def cancel(self) -> None:
        """Mark booking record as cancelled."""
        self.status = "CANCELLED"

    def to_dict(self) -> dict:
        return {
            "booking_id": self.booking_id,
            "customer_id": self.customer_id,
            "movie_id": self.movie_id,
            "show_time": self.show_time,
            "seat_id": self.seat_id,
            "status": self.status,
            "timestamp": self.timestamp,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Booking":
        return cls(
            booking_id=data["booking_id"],
            customer_id=data["customer_id"],
            movie_id=data["movie_id"],
            show_time=data["show_time"],
            seat_id=data["seat_id"],
            status=data.get("status", "CONFIRMED"),
            timestamp=data.get("timestamp"),
        )

    def __repr__(self) -> str:
        return f"<Booking {self.booking_id}: Cust {self.customer_id} -> Movie {self.movie_id} {self.show_time} Seat {self.seat_id} [{self.status}]>"
