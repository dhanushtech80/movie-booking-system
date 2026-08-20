"""
exceptions.py
Custom exception hierarchy for the Movie Ticket Booking System.
"""

class MovieBookingException(Exception):
    """Base exception for all domain-specific errors in the booking system."""
    pass

class MovieNotFoundException(MovieBookingException):
    """Raised when a requested movie ID does not exist."""
    def __init__(self, movie_id: str):
        super().__init__(f"Movie with ID '{movie_id}' was not found.")
        self.movie_id = movie_id

class ShowNotFoundException(MovieBookingException):
    """Raised when a showtime or show ID is invalid or does not exist."""
    def __init__(self, movie_id: str, show_time: str):
        super().__init__(f"No show found for Movie ID '{movie_id}' at time '{show_time}'.")
        self.movie_id = movie_id
        self.show_time = show_time

class SeatNotFoundException(MovieBookingException):
    """Raised when an invalid seat ID (e.g. 'Z99') is provided."""
    def __init__(self, seat_id: str):
        super().__init__(f"Seat ID '{seat_id}' is invalid for this show layout.")
        self.seat_id = seat_id

class SeatAlreadyBookedException(MovieBookingException):
    """Raised when attempting to book a seat that is already reserved."""
    def __init__(self, seat_id: str, show_time: str):
        super().__init__(f"Seat '{seat_id}' is already booked for the {show_time} show.")
        self.seat_id = seat_id
        self.show_time = show_time

class BookingNotFoundException(MovieBookingException):
    """Raised when a booking lookup or cancellation fails."""
    def __init__(self, identifier: str):
        super().__init__(f"No active booking found matching '{identifier}'.")
        self.identifier = identifier
