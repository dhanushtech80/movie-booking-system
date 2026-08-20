"""
main.py
Main entry point for the Movie Ticket Booking System CLI Application.
"""

import sys
import os
from booking_service import BookingService
from storage import JSONStorageManager
from cli import CLIController, Colors

# Enable ANSI colors in Windows terminal
if sys.platform == "win32":
    os.system("")


def main() -> None:
    """Initializes system services, loads persistence data, and starts REPL command loop."""
    service = BookingService()
    storage = JSONStorageManager(filepath="data/data.json")

    # Load existing state or initialize seed data
    loaded = storage.load_state(service)
    if loaded:
        print(Colors.header("[System Info] State restored from 'data/data.json'."))
    else:
        print(Colors.header("[System Info] Initialized new system state with default seed movies & showtimes."))

    controller = CLIController(service=service, storage=storage)
    controller.print_welcome_banner()

    # Main REPL loop
    prompt = f"{Colors.BOLD}{Colors.GREEN}booking-cli>{Colors.RESET} "
    running = True
    while running:
        try:
            cmd = input(prompt)
            running = controller.execute_command_line(cmd)
        except (KeyboardInterrupt, EOFError):
            print(Colors.info("\nExiting system... Saving data..."))
            storage.save_state(service)
            print(Colors.success("Goodbye! 🍿"))
            sys.exit(0)


if __name__ == "__main__":
    main()
