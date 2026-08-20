"""
storage.py
Persistence Layer for Movie Ticket Booking System.
Saves and restores application state to/from JSON file format.
"""

import json
import os
from typing import Tuple
from models import Movie, Show, Customer, Booking
from booking_service import BookingService


class JSONStorageManager:
    """
    Manages loading and saving the system state to a local JSON file.
    Ensures all bookings and seat updates survive application restarts.
    """

    def __init__(self, filepath: str = "data/data.json"):
        self.filepath = filepath
        self._ensure_directory_exists()

    def _ensure_directory_exists(self) -> None:
        """Creates target directory if missing."""
        dir_name = os.path.dirname(self.filepath)
        if dir_name and not os.path.exists(dir_name):
            os.makedirs(dir_name, exist_ok=True)

    def save_state(self, service: BookingService) -> None:
        """Serializes current system state into JSON file."""
        data = {
            "movies": [movie.to_dict() for movie in service.movies.values()],
            "shows": [show.to_dict() for show in service.shows.values()],
            "customers": [cust.to_dict() for cust in service.customers.values()],
            "bookings": [bk.to_dict() for bk in service.bookings.values()],
        }
        with open(self.filepath, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=4)

    def load_state(self, service: BookingService) -> bool:
        """
        Loads system state from JSON file into BookingService.
        Returns True if loaded successfully, False if file did not exist (seeded defaults).
        """
        if not os.path.exists(self.filepath):
            self.seed_default_data(service)
            self.save_state(service)
            return False

        try:
            with open(self.filepath, "r", encoding="utf-8") as f:
                data = json.load(f)

            # Reconstruct Movies
            for m_dict in data.get("movies", []):
                service.add_movie(Movie.from_dict(m_dict))

            # Reconstruct Shows (with saved seat allocations)
            for s_dict in data.get("shows", []):
                show = Show.from_dict(s_dict)
                service.add_show(show)

            # Reconstruct Customers
            for c_dict in data.get("customers", []):
                service.register_customer(Customer.from_dict(c_dict))

            # Reconstruct Bookings
            for b_dict in data.get("bookings", []):
                bk = Booking.from_dict(b_dict)
                service.bookings[bk.booking_id] = bk

            return True

        except (json.JSONDecodeError, KeyError) as err:
            print(f"[Warning] Corrupted JSON file found ({err}). Re-initializing with default data.")
            self.seed_default_data(service)
            self.save_state(service)
            return False

    def seed_default_data(self, service: BookingService) -> None:
        """Populates default sample movies, shows, and default customer for demonstration."""
        service.movies.clear()
        service.shows.clear()
        service.customers.clear()
        service.bookings.clear()

        # Seed Movies
        m1 = Movie("M01", "Inception", "Sci-Fi", 148)
        m2 = Movie("M02", "Interstellar", "Sci-Fi", 169)
        m3 = Movie("M03", "The Dark Knight", "Action", 152)

        service.add_movie(m1)
        service.add_movie(m2)
        service.add_movie(m3)

        # Seed Shows
        s1 = Show("S01", "M01", "4PM", "Screen 1")
        s2 = Show("S02", "M01", "7PM", "Screen 1")
        s3 = Show("S03", "M02", "7PM", "Screen 2")
        s4 = Show("S04", "M02", "9PM", "Screen 2")
        s5 = Show("S05", "M03", "8PM", "Screen 3")

        service.add_show(s1)
        service.add_show(s2)
        service.add_show(s3)
        service.add_show(s4)
        service.add_show(s5)

        # Seed Customer
        c1 = Customer("C01", "John Doe", "john@example.com")
        service.register_customer(c1)
