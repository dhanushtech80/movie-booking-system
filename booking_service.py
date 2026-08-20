"""
booking_service.py
Core Business Logic Layer for Movie Ticket Booking System.
Manages movies, shows, seating allocations, bookings, and cancellations.
"""

import uuid
from typing import Dict, List, Optional
from models import Movie, Show, Seat, Customer, Booking
from exceptions import (
    MovieNotFoundException,
    ShowNotFoundException,
    SeatNotFoundException,
    SeatAlreadyBookedException,
    BookingNotFoundException,
)


class BookingService:
    """
    Central business service governing all system operations:
    - Movie and Show management
    - Seat availability queries & rendering
    - Transactional seat booking (seat-aware double-booking prevention)
    - Ticket cancellations
    """

    def __init__(self):
        # Primary storage dictionaries
        self.movies: Dict[str, Movie] = {}            # movie_id -> Movie
        self.shows: Dict[str, Show] = {}              # show_id -> Show
        self.customers: Dict[str, Customer] = {}      # customer_id -> Customer
        self.bookings: Dict[str, Booking] = {}        # booking_id -> Booking

        # Lookup mapping for fast show access: (movie_id, show_time) -> show_id
        self._movie_time_to_show_id: Dict[tuple, str] = {}

    # --- Movie & Show Management ---

    def add_movie(self, movie: Movie) -> None:
        """Registers a new movie in the system."""
        self.movies[movie.movie_id] = movie

    def add_show(self, show: Show) -> None:
        """Registers a new show screening."""
        if show.movie_id not in self.movies:
            raise MovieNotFoundException(show.movie_id)
        self.shows[show.show_id] = show
        key = (show.movie_id.upper(), show.show_time.upper())
        self._movie_time_to_show_id[key] = show.show_id

    def register_customer(self, customer: Customer) -> None:
        """Registers a customer profile."""
        self.customers[customer.customer_id] = customer

    def get_movie(self, movie_id: str) -> Movie:
        """Fetches movie by ID, raising MovieNotFoundException if missing."""
        movie_id_upper = movie_id.upper()
        if movie_id_upper not in self.movies:
            raise MovieNotFoundException(movie_id_upper)
        return self.movies[movie_id_upper]

    def get_show_by_movie_and_time(self, movie_id: str, show_time: str) -> Show:
        """
        Fetches show by movie ID and time string.
        Raises MovieNotFoundException or ShowNotFoundException if not found.
        """
        movie = self.get_movie(movie_id)  # Validates movie existence first
        key = (movie.movie_id, show_time.upper())
        show_id = self._movie_time_to_show_id.get(key)
        if not show_id or show_id not in self.shows:
            raise ShowNotFoundException(movie.movie_id, show_time)
        return self.shows[show_id]

    def list_movies(self) -> List[Movie]:
        """Returns all registered movies."""
        return list(self.movies.values())

    def list_shows_for_movie(self, movie_id: str) -> List[Show]:
        """Returns all scheduled shows for a given movie."""
        movie = self.get_movie(movie_id)
        return [show for show in self.shows.values() if show.movie_id == movie.movie_id]

    def list_available_seats(self, movie_id: str, show_time: str) -> List[Seat]:
        """Lists all unbooked seats for a specific movie showtime."""
        show = self.get_show_by_movie_and_time(movie_id, show_time)
        return show.get_available_seats()

    def get_seat_matrix(self, movie_id: str, show_time: str) -> str:
        """Renders visual ASCII seat layout for a show."""
        show = self.get_show_by_movie_and_time(movie_id, show_time)
        return show.display_seat_matrix()

    # --- Core Booking & Cancellation Logic ---

    def book_ticket(
        self,
        movie_id: str,
        show_time: str,
        seat_id: str,
        customer_id: str = "C01",
    ) -> Booking:
        """
        Books a specific seat for a movie showtime.
        Enforces seat-aware reservation check to prevent double-booking.

        Raises:
        - MovieNotFoundException
        - ShowNotFoundException
        - SeatNotFoundException
        - SeatAlreadyBookedException
        """
        show = self.get_show_by_movie_and_time(movie_id, show_time)
        seat = show.get_seat(seat_id)

        if not seat:
            raise SeatNotFoundException(seat_id)

        if seat.is_booked:
            raise SeatAlreadyBookedException(seat.seat_id, show.show_time)

        # Execute seat allocation
        seat.book(customer_id)

        # Generate unique booking ID
        booking_id = f"BK-{uuid.uuid4().hex[:6].upper()}"
        booking = Booking(
            booking_id=booking_id,
            customer_id=customer_id,
            movie_id=show.movie_id,
            show_time=show.show_time,
            seat_id=seat.seat_id,
            status="CONFIRMED",
        )
        self.bookings[booking_id] = booking
        return booking

    def cancel_ticket(self, movie_id: str, show_time: str, seat_id: str) -> Booking:
        """
        Cancels a booking by movie ID, showtime, and seat ID.
        Releases seat for future bookings and updates booking status to CANCELLED.

        Raises:
        - MovieNotFoundException
        - ShowNotFoundException
        - SeatNotFoundException
        - BookingNotFoundException
        """
        show = self.get_show_by_movie_and_time(movie_id, show_time)
        seat = show.get_seat(seat_id)

        if not seat:
            raise SeatNotFoundException(seat_id)

        if not seat.is_booked:
            raise BookingNotFoundException(f"Seat '{seat_id}' on {show.show_time} is not currently booked")

        # Locate the active booking record
        target_booking = None
        for b in self.bookings.values():
            if (
                b.movie_id == show.movie_id
                and b.show_time == show.show_time
                and b.seat_id == seat.seat_id
                and b.status == "CONFIRMED"
            ):
                target_booking = b
                break

        # Release seat state
        seat.cancel()

        if target_booking:
            target_booking.cancel()
            return target_booking
        else:
            # Fallback record creation if booking was external/deserialized
            bk_id = f"BK-CANCELLED-{seat.seat_id}"
            new_cancellation = Booking(
                booking_id=bk_id,
                customer_id="UNKNOWN",
                movie_id=show.movie_id,
                show_time=show.show_time,
                seat_id=seat.seat_id,
                status="CANCELLED",
            )
            self.bookings[bk_id] = new_cancellation
            return new_cancellation

    def get_booking(self, booking_id: str) -> Booking:
        """Fetches booking record by ID."""
        booking_id_upper = booking_id.upper()
        if booking_id_upper not in self.bookings:
            raise BookingNotFoundException(booking_id_upper)
        return self.bookings[booking_id_upper]

    def list_all_bookings(self) -> List[Booking]:
        """Returns all booking audit records."""
        return list(self.bookings.values())
