"""
cli.py
Command Line Interface (CLI) & Command Parser.
Handles interactive menu choices, direct command parsing, and colored topic outputs.
"""

import sys
import os
from booking_service import BookingService
from storage import JSONStorageManager
from exceptions import MovieBookingException

# Enable ANSI escape sequences on Windows console
if sys.platform == "win32":
    os.system("")

# Reconfigure stdout for UTF-8 compatibility
if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass


class Colors:
    """ANSI Escape Codes for Terminal Text Coloring and Formatting."""
    RESET = "\033[0m"
    BOLD = "\033[1m"
    RED = "\033[91m"
    GREEN = "\033[92m"
    YELLOW = "\033[93m"
    BLUE = "\033[94m"
    MAGENTA = "\033[95m"
    CYAN = "\033[96m"
    WHITE = "\033[97m"

    @classmethod
    def header(cls, text: str) -> str:
        return f"{cls.BOLD}{cls.CYAN}{text}{cls.RESET}"

    @classmethod
    def title(cls, text: str) -> str:
        return f"{cls.BOLD}{cls.MAGENTA}{text}{cls.RESET}"

    @classmethod
    def success(cls, text: str) -> str:
        return f"{cls.BOLD}{cls.GREEN}{text}{cls.RESET}"

    @classmethod
    def error(cls, text: str) -> str:
        return f"{cls.BOLD}{cls.RED}{text}{cls.RESET}"

    @classmethod
    def warning(cls, text: str) -> str:
        return f"{cls.BOLD}{cls.YELLOW}{text}{cls.RESET}"

    @classmethod
    def info(cls, text: str) -> str:
        return f"{cls.BOLD}{cls.BLUE}{text}{cls.RESET}"

    @classmethod
    def cmd(cls, text: str) -> str:
        return f"{cls.BOLD}{cls.YELLOW}{text}{cls.RESET}"


class CLIController:
    """
    Controller responsible for parsing user input, orchestrating
    business actions, and formatting friendly colored console output.
    """

    def __init__(self, service: BookingService, storage: JSONStorageManager):
        self.service = service
        self.storage = storage

    def print_welcome_banner(self) -> None:
        """Prints the system header banner in bold colored styling."""
        print(Colors.title("=" * 60))
        print(Colors.title("          MOVIE TICKET BOOKING SYSTEM          "))
        print(Colors.title("=" * 60))
        print(f"Type {Colors.cmd('HELP')} for available direct commands or {Colors.cmd('MENU')} for options.")
        print(Colors.title("-" * 60))

    def print_help(self) -> None:
        """Displays command cheatsheet with highlighted topics and commands."""
        print(f"\n{Colors.header('--- DIRECT COMMAND CHEATSHEET ---')}")
        print(f"  {Colors.cmd('BOOK <MOVIE_ID> <SHOW_TIME> <SEAT_ID>')}   -> Book ticket (e.g. BOOK M01 7PM A10)")
        print(f"  {Colors.cmd('CANCEL <MOVIE_ID> <SHOW_TIME> <SEAT_ID>')} -> Cancel booking (e.g. CANCEL M01 7PM A10)")
        print(f"  {Colors.cmd('MOVIES')}                                  -> List all available movies")
        print(f"  {Colors.cmd('SHOWS <MOVIE_ID>')}                        -> List shows for a movie (e.g. SHOWS M01)")
        print(f"  {Colors.cmd('SEATS <MOVIE_ID> <SHOW_TIME>')}            -> Render seat layout grid (e.g. SEATS M01 7PM)")
        print(f"  {Colors.cmd('BOOKINGS')}                                -> View all booking audit records")
        print(f"  {Colors.cmd('MENU')}                                    -> Open step-by-step interactive menu")
        print(f"  {Colors.cmd('HELP')}                                    -> Show this cheatsheet")
        print(f"  {Colors.cmd('EXIT')}                                    -> Save and exit system")
        print(Colors.header("------------------------------------\n"))

    def execute_command_line(self, command_str: str) -> bool:
        """
        Parses and executes a direct command string.
        Returns False if the command was 'EXIT', True otherwise.
        """
        tokens = command_str.strip().split()
        if not tokens:
            return True

        action = tokens[0].upper()

        try:
            if action == "EXIT":
                print(Colors.info("[INFO] Saving system data... Goodbye!"))
                self.storage.save_state(self.service)
                return False

            elif action == "HELP":
                self.print_help()

            elif action == "MOVIES":
                self.handle_list_movies()

            elif action == "SHOWS":
                if len(tokens) < 2:
                    print(Colors.error("[ERROR] Usage: SHOWS <MOVIE_ID> (e.g., SHOWS M01)"))
                else:
                    self.handle_list_shows(tokens[1])

            elif action == "SEATS":
                if len(tokens) < 3:
                    print(Colors.error("[ERROR] Usage: SEATS <MOVIE_ID> <SHOW_TIME> (e.g., SEATS M01 7PM)"))
                else:
                    self.handle_show_seats(tokens[1], tokens[2])

            elif action == "BOOK":
                if len(tokens) < 4:
                    print(Colors.error("[ERROR] Usage: BOOK <MOVIE_ID> <SHOW_TIME> <SEAT_ID> (e.g., BOOK M01 7PM A10)"))
                else:
                    self.handle_book_ticket(tokens[1], tokens[2], tokens[3])

            elif action == "CANCEL":
                if len(tokens) < 4:
                    print(Colors.error("[ERROR] Usage: CANCEL <MOVIE_ID> <SHOW_TIME> <SEAT_ID> (e.g., CANCEL M01 7PM A10)"))
                else:
                    self.handle_cancel_ticket(tokens[1], tokens[2], tokens[3])

            elif action == "BOOKINGS":
                self.handle_list_bookings()

            elif action == "MENU":
                self.run_interactive_menu()

            else:
                print(Colors.error(f"[ERROR] Unknown command '{action}'. Type 'HELP' to see valid commands."))

        except MovieBookingException as e:
            print(Colors.error(f"[REJECTED] {e}"))
        except Exception as e:
            print(Colors.error(f"[ERROR] Unexpected Error: {e}"))

        return True

    # --- Command Handlers ---

    def handle_list_movies(self) -> None:
        """Prints movie catalog with colored topic headers."""
        movies = self.service.list_movies()
        print(f"\n{Colors.header('--- AVAILABLE MOVIES ---')}")
        if not movies:
            print(Colors.warning("No movies currently scheduled."))
            return
        for m in movies:
            m_id = Colors.cmd(f"[{m.movie_id}]")
            title = f"{Colors.BOLD}{m.title:<20}{Colors.RESET}"
            print(f"  {m_id} {title} | Genre: {Colors.CYAN}{m.genre:<10}{Colors.RESET} | Duration: {m.duration_mins} mins")
        print(Colors.header("------------------------\n"))

    def handle_list_shows(self, movie_id: str) -> None:
        """Prints shows for a movie with topic color highlights."""
        shows = self.service.list_shows_for_movie(movie_id)
        movie = self.service.get_movie(movie_id)
        header_text = f"--- SHOWTIMES FOR '{movie.title}' [{movie.movie_id}] ---"
        print(f"\n{Colors.header(header_text)}")
        if not shows:
            print(Colors.warning("No shows found for this movie."))
            return
        for s in shows:
            avail = len(s.get_available_seats())
            total = len(s.seats)
            avail_str = Colors.success(f"{avail}/{total}") if avail > 0 else Colors.error(f"{avail}/{total}")
            print(f"  Show ID: {Colors.cmd(s.show_id)} | Time: {Colors.BOLD}{s.show_time:<6}{Colors.RESET} | {s.screen_name:<10} | Available Seats: {avail_str}")
        print(Colors.header("--------------------------------------------------\n"))

    def handle_show_seats(self, movie_id: str, show_time: str) -> None:
        """Displays seat matrix map."""
        matrix = self.service.get_seat_matrix(movie_id, show_time)
        print(matrix)

    def handle_book_ticket(self, movie_id: str, show_time: str, seat_id: str, customer_id: str = "C01") -> None:
        """Processes seat reservation with success color highlighting."""
        booking = self.service.book_ticket(movie_id, show_time, seat_id, customer_id)
        self.storage.save_state(self.service)
        print(f"\n{Colors.success('[CONFIRMED] Ticket booked successfully!')}")
        print(f"   Booking ID : {Colors.cmd(booking.booking_id)}")
        print(f"   Movie ID   : {Colors.BOLD}{booking.movie_id}{Colors.RESET}")
        print(f"   Show Time  : {Colors.BOLD}{booking.show_time}{Colors.RESET}")
        print(f"   Seat ID    : {Colors.success(booking.seat_id)}")
        print(f"   Status     : {Colors.success(booking.status)}\n")

    def handle_cancel_ticket(self, movie_id: str, show_time: str, seat_id: str) -> None:
        """Processes ticket cancellation with warning color highlighting."""
        booking = self.service.cancel_ticket(movie_id, show_time, seat_id)
        self.storage.save_state(self.service)
        print(f"\n{Colors.warning('[CANCELLED] Ticket booking updated.')}")
        print(f"   Booking ID : {Colors.cmd(booking.booking_id)}")
        print(f"   Seat ID    : {Colors.warning(booking.seat_id)} is now available for {booking.show_time} show.\n")

    def handle_list_bookings(self) -> None:
        """Displays audit log of all bookings with colored topic header."""
        bookings = self.service.list_all_bookings()
        print(f"\n{Colors.header('--- ALL BOOKING RECORDS ---')}")
        if not bookings:
            print(Colors.warning("No bookings recorded yet."))
            return
        for b in bookings:
            status_str = Colors.success(b.status) if b.status == "CONFIRMED" else Colors.warning(b.status)
            print(f"  [{Colors.cmd(b.booking_id)}] Cust: {b.customer_id} | Movie: {b.movie_id} | Time: {Colors.BOLD}{b.show_time:<5}{Colors.RESET} | Seat: {Colors.BOLD}{b.seat_id:<4}{Colors.RESET} | Status: {status_str}")
        print(Colors.header("---------------------------\n"))

    # --- Interactive Menu System ---

    def run_interactive_menu(self) -> None:
        """Presents guided step-by-step menu choices with topic formatting."""
        while True:
            print(f"\n{Colors.title('=== INTERACTIVE MENU ===')}")
            print(f"  {Colors.cmd('1.')} List All Movies")
            print(f"  {Colors.cmd('2.')} List Shows for a Movie")
            print(f"  {Colors.cmd('3.')} View Seat Map")
            print(f"  {Colors.cmd('4.')} Book a Ticket")
            print(f"  {Colors.cmd('5.')} Cancel a Booking")
            print(f"  {Colors.cmd('6.')} View Booking History")
            print(f"  {Colors.cmd('7.')} Return to Command Line Mode")
            print(Colors.title("========================="))
            choice = input(f"{Colors.BOLD}Select an option (1-7): {Colors.RESET}").strip()

            try:
                if choice == "1":
                    self.handle_list_movies()
                elif choice == "2":
                    m_id = input(f"{Colors.BOLD}Enter Movie ID (e.g. M01): {Colors.RESET}").strip()
                    self.handle_list_shows(m_id)
                elif choice == "3":
                    m_id = input(f"{Colors.BOLD}Enter Movie ID (e.g. M01): {Colors.RESET}").strip()
                    s_time = input(f"{Colors.BOLD}Enter Show Time (e.g. 7PM): {Colors.RESET}").strip()
                    self.handle_show_seats(m_id, s_time)
                elif choice == "4":
                    m_id = input(f"{Colors.BOLD}Enter Movie ID (e.g. M01): {Colors.RESET}").strip()
                    s_time = input(f"{Colors.BOLD}Enter Show Time (e.g. 7PM): {Colors.RESET}").strip()
                    seat = input(f"{Colors.BOLD}Enter Seat ID (e.g. A10): {Colors.RESET}").strip()
                    self.handle_book_ticket(m_id, s_time, seat)
                elif choice == "5":
                    m_id = input(f"{Colors.BOLD}Enter Movie ID (e.g. M01): {Colors.RESET}").strip()
                    s_time = input(f"{Colors.BOLD}Enter Show Time (e.g. 7PM): {Colors.RESET}").strip()
                    seat = input(f"{Colors.BOLD}Enter Seat ID (e.g. A10): {Colors.RESET}").strip()
                    self.handle_cancel_ticket(m_id, s_time, seat)
                elif choice == "6":
                    self.handle_list_bookings()
                elif choice == "7":
                    print(Colors.info("Returning to command parser mode..."))
                    break
                else:
                    print(Colors.error("[ERROR] Invalid option. Please choose between 1 and 7."))
            except MovieBookingException as e:
                print(Colors.error(f"[REJECTED] {e}"))
            except Exception as e:
                print(Colors.error(f"[ERROR] Error: {e}"))
