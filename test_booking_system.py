"""
test_booking_system.py
Automated Unit Test Suite for Movie Ticket Booking System.
Uses standard library unittest framework.
"""

import os
import unittest
from models import Movie, Show
from booking_service import BookingService
from storage import JSONStorageManager
from exceptions import (
    MovieNotFoundException,
    ShowNotFoundException,
    SeatNotFoundException,
    SeatAlreadyBookedException,
    BookingNotFoundException,
)


class TestMovieBookingSystem(unittest.TestCase):
    """Unit test suite verifying core business rules, error handling, and persistence."""

    def setUp(self):
        """Initializes a fresh BookingService instance before each test."""
        self.service = BookingService()

        # Add seed movie and show
        self.movie = Movie("M01", "Inception", "Sci-Fi", 148)
        self.show = Show("S01", "M01", "7PM", "Screen 1")

        self.service.add_movie(self.movie)
        self.service.add_show(self.show)

        self.test_json_path = "data/test_temp_data.json"

    def tearDown(self):
        """Cleans up temporary test files after each test."""
        if os.path.exists(self.test_json_path):
            os.remove(self.test_json_path)

    # --- Test Case 1: Normal Successful Booking ---
    def test_successful_booking(self):
        """Verify that an available seat can be successfully booked."""
        booking = self.service.book_ticket(movie_id="M01", show_time="7PM", seat_id="A10", customer_id="C01")

        self.assertIsNotNone(booking)
        self.assertEqual(booking.seat_id, "A10")
        self.assertEqual(booking.status, "CONFIRMED")

        # Verify seat state
        seat = self.show.get_seat("A10")
        self.assertTrue(seat.is_booked)
        self.assertEqual(seat.customer_id, "C01")

    # --- Test Case 2: Double-Booking Prevention (Duplicate) ---
    def test_double_booking_prevention(self):
        """Verify that attempting to book an already booked seat raises SeatAlreadyBookedException."""
        # First booking succeeds
        self.service.book_ticket("M01", "7PM", "A10", "C01")

        # Second booking for the same seat must fail
        with self.assertRaises(SeatAlreadyBookedException):
            self.service.book_ticket("M01", "7PM", "A10", "C02")

    # --- Test Case 3: Invalid Movie or Show Lookup (Invalid Inputs) ---
    def test_invalid_movie_or_show(self):
        """Verify that invalid movie IDs or showtimes raise appropriate exceptions."""
        with self.assertRaises(MovieNotFoundException):
            self.service.book_ticket("INVALID_M99", "7PM", "A10")

        with self.assertRaises(ShowNotFoundException):
            self.service.book_ticket("M01", "11PM", "A10")

    # --- Test Case 4: Invalid Seat ID (Boundary Condition) ---
    def test_invalid_seat_id(self):
        """Verify that attempting to book a non-existent seat (e.g. Z99) raises SeatNotFoundException."""
        with self.assertRaises(SeatNotFoundException):
            self.service.book_ticket("M01", "7PM", "Z99")

    # --- Test Case 5: Cancellation & Re-booking Flow ---
    def test_cancellation_and_rebooking(self):
        """Verify ticket cancellation frees seat for subsequent re-booking."""
        # Book seat
        bk1 = self.service.book_ticket("M01", "7PM", "B5", "C01")
        self.assertEqual(bk1.status, "CONFIRMED")

        # Cancel booking
        cancelled_bk = self.service.cancel_ticket("M01", "7PM", "B5")
        self.assertEqual(cancelled_bk.status, "CANCELLED")

        # Check seat is free again
        seat = self.show.get_seat("B5")
        self.assertFalse(seat.is_booked)

        # Re-book seat by another customer
        bk2 = self.service.book_ticket("M01", "7PM", "B5", "C02")
        self.assertEqual(bk2.status, "CONFIRMED")
        self.assertEqual(seat.customer_id, "C02")

    # --- Test Case 6: Data Persistence & Reload ---
    def test_json_persistence_reload(self):
        """Verify application state survives save and reload from JSON storage."""
        storage = JSONStorageManager(filepath=self.test_json_path)

        # Make a booking and save
        self.service.book_ticket("M01", "7PM", "C3", "C01")
        storage.save_state(self.service)

        # Re-instantiate a fresh BookingService and load
        new_service = BookingService()
        storage.load_state(new_service)

        # Verify movie, show, seat, and booking data reloaded correctly
        reloaded_show = new_service.get_show_by_movie_and_time("M01", "7PM")
        reloaded_seat = reloaded_show.get_seat("C3")

        self.assertTrue(reloaded_seat.is_booked)
        self.assertEqual(len(new_service.list_all_bookings()), 1)


if __name__ == "__main__":
    unittest.main()
