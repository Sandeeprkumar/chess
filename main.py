"""
Chess Game - Main Entry Point
Run this file to start the chess game
"""

import tkinter as tk  # Import tkinter for GUI
from chess_gui import ChessGUI  # Import the main GUI class

def main():
    """Main function to start the chess game"""
    root = tk.Tk()  # Create the main window
    app = ChessGUI(root)  # Initialize the chess GUI application
    root.mainloop()  # Start the GUI event loop

if __name__ == "__main__":  # Run main function when script is executed directly
    main()  # Start the application

