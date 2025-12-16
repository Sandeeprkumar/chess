"""
Chess GUI - User interface for the chess game
"""

import tkinter as tk  # GUI framework
from tkinter import messagebox, ttk  # Dialog boxes and themed widgets
from chess_engine import ChessBoard, Piece  # Game logic and pieces
from chess_ai import ChessAI  # Computer opponent
import threading  # For multi-threading (if needed)
import time  # For delays
import sys  # System operations
import platform  # Platform detection for sound

# Sound effects using system beep (cross-platform)
try:
    if platform.system() == "Windows":
        import winsound
        def play_sound(sound_type):
            if sound_type == "move":
                winsound.Beep(800, 100)
            elif sound_type == "capture":
                winsound.Beep(600, 150)
            elif sound_type == "check":
                winsound.Beep(1000, 200)
            elif sound_type == "promotion":
                winsound.Beep(1200, 200)
    else:
        # For macOS and Linux
        import os
        def play_sound(sound_type):
            if sound_type == "move":
                os.system("printf '\a'")
            elif sound_type == "capture":
                os.system("printf '\a\a'")
            elif sound_type == "check":
                os.system("printf '\a\a\a'")
            elif sound_type == "promotion":
                os.system("printf '\a\a\a\a'")
except:
    def play_sound(sound_type):
        pass  # Silent if sound not available

class ChessGUI:
    """Main GUI for chess game"""
    
    def __init__(self, root):
        self.root = root  # Main window
        self.root.title("Chess Game - Play Against Computer")  # Window title
        self.root.geometry("800x850")  # Window size
        self.root.configure(bg="#1a1a2e")  # Dark background color
        
        self.board = ChessBoard()  # Initialize chess board
        self.selected_square = None  # Currently selected square (row, col)
        self.valid_moves = []  # List of valid moves for selected piece
        self.game_mode = None  # Current game mode (player_vs_ai, etc.)
        self.ai_white = None  # AI for white pieces
        self.ai_black = None  # AI for black pieces
        self.ai_difficulty = 'medium'  # AI difficulty level
        self.player_white_id = "Player 1"  # White player name/ID
        self.player_black_id = "Computer"  # Black player name/ID
        self.sound_enabled = True  # Sound effects toggle
        self.menu_visible = False  # Menu panel visibility
        self.last_move_from = None  # Last move source square
        self.last_move_to = None  # Last move destination square
        self.board_flipped = False  # Board orientation (flipped when playing as black)
        
        self.setup_ui()  # Create the user interface
        self.show_mode_selection()  # Show mode selection dialog
    
    def setup_ui(self):
        """Setup the user interface"""
        # Main frame with attractive dark background
        main_frame = tk.Frame(self.root, bg="#1a1a2e")
        main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # Top player info panel (White/Upper side)
        top_player_frame = tk.Frame(main_frame, bg="#16213e", relief=tk.RAISED, bd=2)
        top_player_frame.pack(side=tk.TOP, fill=tk.X, pady=(0, 10))
        
        # White player info
        white_info_frame = tk.Frame(top_player_frame, bg="#16213e")
        white_info_frame.pack(side=tk.LEFT, padx=20, pady=15)
        
        tk.Label(white_info_frame, text="WHITE", font=("Arial", 14, "bold"), 
                bg="#16213e", fg="#ecf0f1").pack()
        self.white_player_label = tk.Label(white_info_frame, text="Player 1", 
                                           font=("Arial", 16, "bold"), 
                                           bg="#16213e", fg="#3498db")
        self.white_player_label.pack(pady=(5, 0))
        self.white_status_label = tk.Label(white_info_frame, text="●", 
                                           font=("Arial", 20), bg="#16213e", fg="#95a5a6")
        self.white_status_label.pack(pady=(5, 0))
        
        # Center status
        center_frame = tk.Frame(top_player_frame, bg="#16213e")
        center_frame.pack(side=tk.LEFT, expand=True, fill=tk.BOTH)
        
        self.status_label = tk.Label(center_frame, text="Select Game Mode", 
                                     font=("Arial", 16, "bold"), bg="#16213e", fg="#e74c3c")
        self.status_label.pack(pady=10)
        
        # Menu button (hamburger style)
        menu_button_frame = tk.Frame(center_frame, bg="#16213e")
        menu_button_frame.pack()
        
        self.menu_button = tk.Button(menu_button_frame, text="☰ MENU", 
                                    bg="#e74c3c", fg="white", font=("Arial", 12, "bold"),
                                    relief=tk.FLAT, bd=0, activebackground="#c0392b",
                                    width=10, height=1, cursor="hand2",
                                    command=self.toggle_menu)
        self.menu_button.pack()
        
        # Menu panel (hidden by default)
        self.menu_panel = tk.Frame(center_frame, bg="#16213e", relief=tk.RAISED, bd=2)
        self.menu_panel.pack_forget()  # Hidden initially
        
        menu_button_style = {"bg": "#3498db", "fg": "white", "font": ("Arial", 10, "bold"),
                            "relief": tk.FLAT, "bd": 0, "activebackground": "#2980b9",
                            "width": 15, "height": 1, "cursor": "hand2"}
        
        tk.Button(self.menu_panel, text="New Game", command=self.new_game, **menu_button_style).pack(pady=3)
        tk.Button(self.menu_panel, text="Instructions", command=self.show_instructions, **menu_button_style).pack(pady=3)
        tk.Button(self.menu_panel, text="Change Mode", command=self.show_mode_selection, **menu_button_style).pack(pady=3)
        
        # Sound toggle
        self.sound_var = tk.BooleanVar(value=True)
        sound_check = tk.Checkbutton(self.menu_panel, text="Sound Effects", 
                                    variable=self.sound_var, bg="#16213e", fg="#ecf0f1",
                                    selectcolor="#2c3e50", activebackground="#16213e",
                                    font=("Arial", 10), command=self.toggle_sound)
        sound_check.pack(pady=3)
        
        # Black player info
        black_info_frame = tk.Frame(top_player_frame, bg="#16213e")
        black_info_frame.pack(side=tk.RIGHT, padx=20, pady=15)
        
        tk.Label(black_info_frame, text="BLACK", font=("Arial", 14, "bold"), 
                bg="#16213e", fg="#ecf0f1").pack()
        self.black_player_label = tk.Label(black_info_frame, text="Computer", 
                                           font=("Arial", 16, "bold"), 
                                           bg="#16213e", fg="#e74c3c")
        self.black_player_label.pack(pady=(5, 0))
        self.black_status_label = tk.Label(black_info_frame, text="●", 
                                           font=("Arial", 20), bg="#16213e", fg="#95a5a6")
        self.black_status_label.pack(pady=(5, 0))
        
        # Board container - centered
        board_wrapper = tk.Frame(main_frame, bg="#1a1a2e")
        board_wrapper.pack(expand=True, pady=10)
        
        # Board frame with elegant border and shadow effect
        board_container = tk.Frame(board_wrapper, bg="#0f3460", relief=tk.RAISED, bd=4)
        board_container.pack(padx=10, pady=10)
        
        board_frame = tk.Frame(board_container, bg="#0f3460")
        board_frame.pack(padx=8, pady=8)
        
        # Create board squares with attractive colors
        self.squares = [[None for _ in range(8)] for _ in range(8)]
        self.piece_labels = [[None for _ in range(8)] for _ in range(8)]
        
        # Add rank labels (1-8) and file labels (a-h) - will be updated based on board orientation
        self.col_labels = ['a', 'b', 'c', 'd', 'e', 'f', 'g', 'h']  # File labels
        self.rank_labels = []  # Will store rank label widgets for updating
        
        # Top file labels (will flip when board is flipped)
        self.top_file_labels = []
        for col in range(8):
            label = tk.Label(board_frame, text="", font=("Arial", 10, "bold"),
                           bg="#0f3460", fg="#ecf0f1", width=10)
            label.grid(row=0, column=col+1, sticky="n")
            self.top_file_labels.append(label)
        
        # Bottom file labels (will flip when board is flipped)
        self.bottom_file_labels = []
        for col in range(8):
            label = tk.Label(board_frame, text="", font=("Arial", 10, "bold"),
                           bg="#0f3460", fg="#ecf0f1", width=10)
            label.grid(row=9, column=col+1, sticky="s")
            self.bottom_file_labels.append(label)
        
        # Left rank labels (will flip when board is flipped)
        self.left_rank_labels = []
        for row in range(8):
            label = tk.Label(board_frame, text="", font=("Arial", 10, "bold"),
                           bg="#0f3460", fg="#ecf0f1", width=2)
            label.grid(row=row+1, column=0, sticky="w")
            self.left_rank_labels.append(label)
        
        # Right rank labels (will flip when board is flipped)
        self.right_rank_labels = []
        for row in range(8):
            label = tk.Label(board_frame, text="", font=("Arial", 10, "bold"),
                           bg="#0f3460", fg="#ecf0f1", width=2)
            label.grid(row=row+1, column=9, sticky="e")
            self.right_rank_labels.append(label)
        
        # Update labels based on board orientation
        self._update_board_labels()
        
        for row in range(8):
            for col in range(8):
                # Elegant chess board colors
                color = "#f0d9b5" if (row + col) % 2 == 0 else "#b58863"
                square = tk.Frame(board_frame, width=80, height=80, bg=color, 
                                 relief=tk.FLAT, borderwidth=0)
                square.grid(row=row+1, column=col+1, padx=0, pady=0)
                square.bind("<Button-1>", lambda e, r=row, c=col: self.on_square_click(r, c))
                square.bind("<Enter>", lambda e, r=row, c=col: self.on_square_enter(r, c))
                square.bind("<Leave>", lambda e, r=row, c=col: self.on_square_leave(r, c))
                self.squares[row][col] = square
                
                # Label for piece with better styling
                label = tk.Label(square, text="", font=("Arial", 48), bg=color, fg="#2c3e50")
                label.place(relx=0.5, rely=0.5, anchor=tk.CENTER)
                label.bind("<Button-1>", lambda e, r=row, c=col: self.on_square_click(r, c))
                self.piece_labels[row][col] = label
        
        # Bottom player info panel (shows both players at bottom of screen)
        bottom_player_frame = tk.Frame(main_frame, bg="#16213e", relief=tk.RAISED, bd=3)
        bottom_player_frame.pack(side=tk.BOTTOM, fill=tk.X, pady=(15, 0))
        
        # Left side - Black player info (bottom of screen)
        black_info_frame_bottom = tk.Frame(bottom_player_frame, bg="#16213e", relief=tk.RAISED, bd=2)
        black_info_frame_bottom.pack(side=tk.LEFT, padx=25, pady=18)
        
        tk.Label(black_info_frame_bottom, text="BLACK PLAYER", font=("Arial", 15, "bold"), 
                bg="#16213e", fg="#ecf0f1").pack()
        self.black_player_label_bottom = tk.Label(black_info_frame_bottom, text="Computer", 
                                                   font=("Arial", 18, "bold"), 
                                                   bg="#16213e", fg="#e74c3c")
        self.black_player_label_bottom.pack(pady=(8, 0))
        self.black_status_label_bottom = tk.Label(black_info_frame_bottom, text="●", 
                                                   font=("Arial", 24), bg="#16213e", fg="#95a5a6")
        self.black_status_label_bottom.pack(pady=(8, 0))
        
        # Center space for bottom (empty space)
        bottom_center = tk.Frame(bottom_player_frame, bg="#16213e")
        bottom_center.pack(side=tk.LEFT, expand=True, fill=tk.BOTH)
        
        # Right side - White player info (bottom of screen)
        white_info_frame_bottom = tk.Frame(bottom_player_frame, bg="#16213e", relief=tk.RAISED, bd=2)
        white_info_frame_bottom.pack(side=tk.RIGHT, padx=25, pady=18)
        
        tk.Label(white_info_frame_bottom, text="WHITE PLAYER", font=("Arial", 15, "bold"), 
                bg="#16213e", fg="#ecf0f1").pack()
        self.white_player_label_bottom = tk.Label(white_info_frame_bottom, text="Player 1", 
                                                   font=("Arial", 18, "bold"), 
                                                   bg="#16213e", fg="#3498db")
        self.white_player_label_bottom.pack(pady=(8, 0))
        self.white_status_label_bottom = tk.Label(white_info_frame_bottom, text="●", 
                                                   font=("Arial", 24), bg="#16213e", fg="#95a5a6")
        self.white_status_label_bottom.pack(pady=(8, 0))
        
        self.update_display()
    
    def on_square_enter(self, display_row, display_col):
        """Handle mouse enter on square"""
        row, col = self._unflip_coords(display_row, display_col)  # Convert to board coordinates
        if self.selected_square != (row, col) and (row, col) not in self.valid_moves:
            square = self.squares[display_row][display_col]  # Use display coordinates
            base_color = square.cget("bg")
            # Slightly brighten the square
            if base_color == "#f0d9b5":
                square.config(bg="#f5e6d3")
            elif base_color == "#b58863":
                square.config(bg="#c9a882")
    
    def on_square_leave(self, display_row, display_col):
        """Handle mouse leave on square"""
        row, col = self._unflip_coords(display_row, display_col)  # Convert to board coordinates
        if self.selected_square != (row, col) and (row, col) not in self.valid_moves:
            square = self.squares[display_row][display_col]  # Use display coordinates
            base_color = "#f0d9b5" if (display_row + display_col) % 2 == 0 else "#b58863"
            square.config(bg=base_color)
            label = self.piece_labels[display_row][display_col]
            label.config(bg=base_color)
    
    def toggle_menu(self):
        """Toggle menu visibility"""
        if self.menu_visible:
            self.menu_panel.pack_forget()
            self.menu_visible = False
        else:
            self.menu_panel.pack(pady=5)
            self.menu_visible = True
    
    def toggle_sound(self):
        """Toggle sound effects"""
        self.sound_enabled = self.sound_var.get()
    
    def show_mode_selection(self):
        """Show attractive game mode selection dialog"""
        dialog = tk.Toplevel(self.root)
        dialog.title("Select Game Mode")
        dialog.geometry("600x700")
        dialog.transient(self.root)
        dialog.grab_set()
        dialog.configure(bg="#0f3460")
        
        # Header with gradient effect
        header_frame = tk.Frame(dialog, bg="#16213e", height=100)
        header_frame.pack(fill=tk.X)
        header_frame.pack_propagate(False)
        
        title_label = tk.Label(header_frame, text="♔ CHESS GAME ♔", 
                              font=("Arial", 28, "bold"), 
                              bg="#16213e", fg="#e74c3c")
        title_label.pack(pady=20)
        
        subtitle = tk.Label(header_frame, text="Choose Your Game Mode", 
                           font=("Arial", 14), 
                           bg="#16213e", fg="#ecf0f1")
        subtitle.pack()
        
        # Main content frame
        content_frame = tk.Frame(dialog, bg="#0f3460")
        content_frame.pack(fill=tk.BOTH, expand=True, padx=30, pady=20)
        
        # Difficulty selection with attractive styling
        diff_frame = tk.Frame(content_frame, bg="#16213e", relief=tk.RAISED, bd=3)
        diff_frame.pack(fill=tk.X, pady=15)
        
        tk.Label(diff_frame, text="AI Difficulty Level", font=("Arial", 14, "bold"), 
                bg="#16213e", fg="#3498db").pack(pady=10)
        
        difficulty_var = tk.StringVar(value=self.ai_difficulty)
        difficulty_frame = tk.Frame(diff_frame, bg="#16213e")
        difficulty_frame.pack(pady=10)
        
        diff_colors = {"bg": "#16213e", "fg": "#ecf0f1", "selectcolor": "#0f3460", 
                      "activebackground": "#16213e", "font": ("Arial", 11, "bold"),
                      "indicatoron": 0, "width": 12}
        
        tk.Radiobutton(difficulty_frame, text="★ Easy", variable=difficulty_var, 
                      value="easy", **diff_colors).pack(side=tk.LEFT, padx=8)
        tk.Radiobutton(difficulty_frame, text="★★ Medium", variable=difficulty_var, 
                      value="medium", **diff_colors).pack(side=tk.LEFT, padx=8)
        tk.Radiobutton(difficulty_frame, text="★★★ Hard", variable=difficulty_var, 
                      value="hard", **diff_colors).pack(side=tk.LEFT, padx=8)
        
        # Game mode buttons with icons and attractive styling
        mode_frame = tk.Frame(content_frame, bg="#0f3460")
        mode_frame.pack(fill=tk.BOTH, expand=True, pady=10)
        
        def select_mode(mode):
            self.game_mode = mode
            self.ai_difficulty = difficulty_var.get()
            self.ai_white = ChessAI(self.ai_difficulty) if mode in ['ai_vs_player', 'ai_vs_ai'] else None
            self.ai_black = ChessAI(self.ai_difficulty) if mode in ['player_vs_ai', 'ai_vs_ai'] else None
            
            # Update player IDs based on mode
            if mode == 'player_vs_ai':  # Player plays white
                self.player_white_id = "You"
                self.player_black_id = f"Computer ({self.ai_difficulty.capitalize()})"
                self.board_flipped = False  # Normal orientation (white at bottom for player)
            elif mode == 'ai_vs_player':  # Player plays black
                self.player_white_id = f"Computer ({self.ai_difficulty.capitalize()})"
                self.player_black_id = "You"
                self.board_flipped = True  # Flip board (black at bottom for player)
            elif mode == 'player_vs_player':  # Two players
                self.player_white_id = "Player 1"
                self.player_black_id = "Player 2"
                self.board_flipped = False  # Normal orientation
            elif mode == 'ai_vs_ai':  # Computer vs computer
                self.player_white_id = f"Computer 1 ({self.ai_difficulty.capitalize()})"
                self.player_black_id = f"Computer 2 ({self.ai_difficulty.capitalize()})"
                self.board_flipped = False  # Normal orientation
            
            dialog.destroy()
            self.update_player_info()
            self._update_board_labels()  # Update board labels for new orientation
            self.new_game()
        
        # Attractive mode buttons
        modes = [
            ("👤 Player vs Computer", "You play White", 'player_vs_ai', "#3498db"),
            ("💻 Computer vs Player", "You play Black", 'ai_vs_player', "#e74c3c"),
            ("👥 Player vs Player", "Two Players", 'player_vs_player', "#2ecc71"),
            ("🤖 Computer vs Computer", "Watch AI Play", 'ai_vs_ai', "#f39c12")
        ]
        
        for icon_text, desc_text, mode, color in modes:
            btn_frame = tk.Frame(mode_frame, bg="#16213e", relief=tk.RAISED, bd=2)
            btn_frame.pack(fill=tk.X, pady=8, padx=10)
            
            inner_frame = tk.Frame(btn_frame, bg=color)
            inner_frame.pack(fill=tk.BOTH, expand=True, padx=2, pady=2)
            
            icon_label = tk.Label(inner_frame, text=icon_text, 
                                 font=("Arial", 16, "bold"), 
                                 bg=color, fg="white")
            icon_label.pack(pady=8)
            
            desc_label = tk.Label(inner_frame, text=desc_text, 
                                 font=("Arial", 11), 
                                 bg=color, fg="white")
            desc_label.pack()
            
            # Make entire frame clickable
            for widget in [btn_frame, inner_frame, icon_label, desc_label]:
                widget.bind("<Button-1>", lambda e, m=mode: select_mode(m))
                widget.bind("<Enter>", lambda e, f=inner_frame, c=color: f.config(bg="#2980b9" if c=="#3498db" else "#c0392b" if c=="#e74c3c" else "#27ae60" if c=="#2ecc71" else "#e67e22"))
                widget.bind("<Leave>", lambda e, f=inner_frame, c=color: f.config(bg=c))
            
            inner_frame.config(cursor="hand2")
            btn_frame.config(cursor="hand2")
    
    def new_game(self):
        """Start a new game"""
        self.board = ChessBoard()  # Create new board
        self.selected_square = None  # Clear selection
        self.valid_moves = []  # Clear valid moves
        self.last_move_from = None  # Clear last move
        self.last_move_to = None  # Clear last move
        
        # Hide menu when game starts
        if self.menu_visible:
            self.menu_panel.pack_forget()
            self.menu_visible = False
        
        self._update_board_labels()  # Update rank/file labels for orientation
        self.update_display()  # Update board display (with correct orientation)
        self.update_status()  # Update status labels
        
        # If AI should move first, trigger it
        if self.game_mode == 'ai_vs_player' and self.board.current_turn == 'white':
            self.root.after(500, self.make_ai_move)
        elif self.game_mode == 'ai_vs_ai':
            self.root.after(500, self.ai_move_loop)
    
    def show_promotion_dialog(self, from_row, from_col, to_row, to_col):
        """Show attractive dialog to choose promotion piece"""
        piece = self.board.get_piece(from_row, from_col)
        if not piece or piece.piece_type != 'pawn':
            return None
        
        dialog = tk.Toplevel(self.root)
        dialog.title("Pawn Promotion")
        dialog.geometry("650x450")
        dialog.transient(self.root)
        dialog.grab_set()
        dialog.configure(bg="#0f3460")
        
        # Header
        header_frame = tk.Frame(dialog, bg="#16213e", height=80)
        header_frame.pack(fill=tk.X)
        header_frame.pack_propagate(False)
        
        tk.Label(header_frame, text="♟️ PAWN PROMOTION ♟️", 
                font=("Arial", 24, "bold"), bg="#16213e", fg="#e74c3c").pack(pady=15)
        tk.Label(header_frame, text="Choose a piece to promote your pawn", 
                font=("Arial", 12), bg="#16213e", fg="#ecf0f1").pack()
        
        promotion_choice = {'piece': None}
        
        def select_promotion(piece_type):
            promotion_choice['piece'] = piece_type
            dialog.destroy()
        
        # Piece information with colors
        pieces_info = [
            ('queen', '♕' if piece.color == 'white' else '♛', 'Queen', '#e74c3c', '#c0392b'),
            ('rook', '♖' if piece.color == 'white' else '♜', 'Rook', '#3498db', '#2980b9'),
            ('bishop', '♗' if piece.color == 'white' else '♝', 'Bishop', '#2ecc71', '#27ae60'),
            ('knight', '♘' if piece.color == 'white' else '♞', 'Knight', '#f39c12', '#e67e22')
        ]
        
        # Main container
        main_container = tk.Frame(dialog, bg="#0f3460")
        main_container.pack(fill=tk.BOTH, expand=True, padx=30, pady=20)
        
        # Create attractive buttons for each piece
        for piece_type, symbol, name, color, hover_color in pieces_info:
            btn_container = tk.Frame(main_container, bg="#16213e", relief=tk.RAISED, bd=3)
            btn_container.pack(side=tk.LEFT, padx=15, fill=tk.BOTH, expand=True)
            
            inner_frame = tk.Frame(btn_container, bg=color, relief=tk.FLAT)
            inner_frame.pack(fill=tk.BOTH, expand=True, padx=3, pady=3)
            
            # Large symbol
            symbol_label = tk.Label(inner_frame, text=symbol, 
                                    font=("Arial", 60), bg=color, fg="white")
            symbol_label.pack(pady=15)
            
            # Piece name
            name_label = tk.Label(inner_frame, text=name, 
                                 font=("Arial", 16, "bold"), bg=color, fg="white")
            name_label.pack(pady=5)
            
            # Description
            descriptions = {
                'queen': 'Most Powerful',
                'rook': 'Strong Piece',
                'bishop': 'Diagonal Mover',
                'knight': 'L-Shape Jumper'
            }
            desc_label = tk.Label(inner_frame, text=descriptions[piece_type], 
                                 font=("Arial", 10), bg=color, fg="white")
            desc_label.pack(pady=5)
            
            # Make clickable with hover effect
            def make_clickable(widget, pt=piece_type, c=color, hc=hover_color):
                widget.bind("<Button-1>", lambda e: select_promotion(pt))
                widget.bind("<Enter>", lambda e: inner_frame.config(bg=hc))
                widget.bind("<Leave>", lambda e: inner_frame.config(bg=c))
                widget.config(cursor="hand2")
            
            for widget in [btn_container, inner_frame, symbol_label, name_label, desc_label]:
                make_clickable(widget)
        
        # Wait for dialog to close
        dialog.wait_window()
        return promotion_choice['piece']
    
    def on_square_click(self, display_row, display_col):
        """Handle square click"""
        if not self.game_mode:  # Check if game mode is selected
            messagebox.showinfo("No Mode Selected", "Please select a game mode first!")
            return
        
        if self.board.game_over:  # Check if game has ended
            return
        
        # Convert display coordinates to board coordinates (unflip if needed)
        row, col = self._unflip_coords(display_row, display_col)
        
        # Check if it's AI's turn
        if (self.game_mode == 'player_vs_ai' and self.board.current_turn == 'black') or \
           (self.game_mode == 'ai_vs_player' and self.board.current_turn == 'white'):
            messagebox.showinfo("Not Your Turn", "Wait for the computer to move!")
            return
        
        piece = self.board.get_piece(row, col)  # Get piece at logical board position
        
        # If a square is already selected
        if self.selected_square:
            from_row, from_col = self.selected_square
            
            # If clicking on the same square, deselect
            if (row, col) == (from_row, from_col):
                self.selected_square = None
                self.valid_moves = []
                self.update_display()
                return
            
            # If clicking on a valid move square, make the move
            if (row, col) in self.valid_moves:
                # Check if capturing (before move)
                captured = self.board.get_piece(row, col)
                is_capture = captured is not None
                
                # Check if promotion is needed
                promotion_piece = None
                if self.board.needs_promotion(from_row, from_col, row, col):
                    promotion_piece = self.show_promotion_dialog(from_row, from_col, row, col)
                    if not promotion_piece:
                        # User cancelled, don't make the move
                        return
                
                if self.board.make_move(from_row, from_col, row, col, promotion_piece):
                    # Store last move for indication
                    self.last_move_from = (from_row, from_col)
                    self.last_move_to = (row, col)
                    
                    # Play sound effects
                    if self.sound_enabled:
                        if promotion_piece:
                            play_sound("promotion")
                        elif is_capture:
                            play_sound("capture")
                        else:
                            play_sound("move")
                    
                    self.selected_square = None
                    self.valid_moves = []
                    self.update_display()
                    self.update_status()
                    self.add_to_history(from_row, from_col, row, col)
                    
                    # Check if AI should move next
                    if not self.board.game_over:
                        if (self.game_mode == 'player_vs_ai' and self.board.current_turn == 'black') or \
                           (self.game_mode == 'ai_vs_player' and self.board.current_turn == 'white'):
                            self.root.after(500, self.make_ai_move)
                else:
                    messagebox.showerror("Invalid Move", "That move is not valid!")
                    self.selected_square = None
                    self.valid_moves = []
                    self.update_display()
                return
        
        # Select a new piece
        if piece and piece.color == self.board.current_turn:  # Check if piece belongs to current player
            self.selected_square = (row, col)  # Store logical board coordinates
            self.valid_moves = self.board.get_valid_moves(row, col)  # Get valid moves
            self.update_display()  # Update display
    
    def make_ai_move(self):
        """Make AI move with slower, more visible steps"""
        if self.board.game_over:
            return
        
        ai = self.ai_black if self.board.current_turn == 'black' else self.ai_white
        if not ai:
            return
        
        # Show thinking message
        self.status_label.config(text="Computer is thinking...")
        self.root.update()
        
        # Add delay for thinking (slower)
        self.root.after(800, lambda: self._execute_ai_move(ai))
    
    def _execute_ai_move(self, ai):
        """Execute the AI move with visual indication"""
        move = ai.get_move(self.board)
        if move:
            (from_row, from_col), (to_row, to_col) = move
            
            # Show where computer is moving from (highlight)
            self.last_move_from = (from_row, from_col)
            self.update_display()
            self.root.update()
            
            # Delay before moving
            self.root.after(500, lambda: self._complete_ai_move(from_row, from_col, to_row, to_col))
        else:
            self.update_status()
    
    def _complete_ai_move(self, from_row, from_col, to_row, to_col):
        """Complete the AI move"""
        # Check if promotion is needed - AI always chooses queen
        promotion_piece = None
        if self.board.needs_promotion(from_row, from_col, to_row, to_col):
            promotion_piece = 'queen'  # AI always promotes to queen
        
        # Check if capturing
        captured = self.board.get_piece(to_row, to_col)
        is_capture = captured is not None
        
        if self.board.make_move(from_row, from_col, to_row, to_col, promotion_piece):
            # Store last move for indication
            self.last_move_from = (from_row, from_col)
            self.last_move_to = (to_row, to_col)
            
            # Play sound effects
            if self.sound_enabled:
                if promotion_piece:
                    play_sound("promotion")
                elif is_capture:
                    play_sound("capture")
                else:
                    play_sound("move")
            
            self.update_display()
            self.update_status()
            self.add_to_history(from_row, from_col, to_row, to_col)
            
            # Check if AI should move again (for AI vs AI mode) - slower
            if not self.board.game_over and self.game_mode == 'ai_vs_ai':
                self.root.after(2000, self.make_ai_move)  # 2 seconds between moves
            # Check if it's still AI's turn
            elif not self.board.game_over:
                if (self.game_mode == 'player_vs_ai' and self.board.current_turn == 'black') or \
                   (self.game_mode == 'ai_vs_player' and self.board.current_turn == 'white'):
                    self.root.after(1500, self.make_ai_move)  # 1.5 seconds delay
    
    def ai_move_loop(self):
        """Continuously make AI moves for AI vs AI mode"""
        if self.board.game_over:
            return
        
        # Use make_ai_move which handles everything including promotion
        self.make_ai_move()
    
    def _flip_coords(self, row, col):
        """Convert board coordinates to display coordinates (flip if needed)"""
        if self.board_flipped:  # If board is flipped (playing as black)
            display_row = 7 - row  # Flip rows (0 becomes 7, 7 becomes 0)
            display_col = 7 - col  # Flip columns (mirror horizontally)
            return display_row, display_col
        else:  # Normal orientation
            return row, col
    
    def _unflip_coords(self, display_row, display_col):
        """Convert display coordinates back to board coordinates"""
        if self.board_flipped:  # If board is flipped
            board_row = 7 - display_row  # Reverse flip
            board_col = 7 - display_col  # Reverse flip
            return board_row, board_col
        else:  # Normal orientation
            return display_row, display_col
    
    def _update_board_labels(self):
        """Update rank and file labels based on board orientation"""
        if self.board_flipped:  # Board is flipped (playing as black)
            # Files are reversed (h-a instead of a-h) - from player's perspective
            reversed_files = list(reversed(self.col_labels))
            for i in range(8):
                # Top file labels (show from player's perspective - h at left, a at right)
                self.top_file_labels[i].config(text=reversed_files[i])
                # Bottom file labels
                self.bottom_file_labels[i].config(text=reversed_files[i])
                # Left rank labels (1 at bottom where black pieces are, 8 at top)
                self.left_rank_labels[i].config(text=str(8-i))  # Display row 0 shows rank 8, row 7 shows rank 1
                # Right rank labels
                self.right_rank_labels[i].config(text=str(8-i))
        else:  # Normal orientation (playing as white)
            # Files are normal (a-h)
            for i in range(8):
                # Top file labels (a-h from left to right)
                self.top_file_labels[i].config(text=self.col_labels[i])
                # Bottom file labels
                self.bottom_file_labels[i].config(text=self.col_labels[i])
                # Left rank labels (8 at top where white pieces are, 1 at bottom)
                self.left_rank_labels[i].config(text=str(8-i))  # Display row 0 shows rank 8, row 7 shows rank 1
                # Right rank labels
                self.right_rank_labels[i].config(text=str(8-i))
    
    def update_display(self):
        """Update the board display"""
        for row in range(8):  # Board row (logical)
            for col in range(8):  # Board column (logical)
                display_row, display_col = self._flip_coords(row, col)  # Get display coordinates
                piece = self.board.get_piece(row, col)  # Get piece at logical position
                square = self.squares[display_row][display_col]  # Get square at display position
                label = self.piece_labels[display_row][display_col]  # Get label at display position
                
                # Reset square color (check pattern based on display position)
                base_color = "#f0d9b5" if (display_row + display_col) % 2 == 0 else "#b58863"
                square.config(bg=base_color)
                
                # Highlight last move (from and to squares)
                if self.last_move_from == (row, col) or self.last_move_to == (row, col):
                    # Use a distinct color for last move indication
                    if (display_row + display_col) % 2 == 0:
                        square.config(bg="#fffacd", relief=tk.RAISED, borderwidth=3)
                    else:
                        square.config(bg="#d4af37", relief=tk.RAISED, borderwidth=3)
                # Highlight selected square with attractive color
                elif self.selected_square == (row, col):
                    square.config(bg="#f7dc6f", relief=tk.RAISED, borderwidth=3)
                else:
                    square.config(relief=tk.FLAT, borderwidth=0)
                
                # Highlight valid moves with attractive green
                if (row, col) in self.valid_moves:
                    if self.selected_square != (row, col) and \
                       (row, col) != self.last_move_from and (row, col) != self.last_move_to:
                        square.config(bg="#52be80", relief=tk.RAISED, borderwidth=2)
                
                # Display piece with proper styling
                if piece:
                    label.config(text=piece.get_symbol(), bg=square.cget("bg"))
                    # Make pieces more visible
                    if piece.color == 'white':
                        label.config(fg="#2c3e50")
                    else:
                        label.config(fg="#1a1a1a")
                else:
                    label.config(text="", bg=square.cget("bg"))
    
    def update_status(self):
        """Update status labels"""
        if self.board.game_over:
            if self.board.winner == 'draw':
                self.status_label.config(text="Game Over: Draw!", fg="#f39c12")
            else:
                winner_text = "White" if self.board.winner == 'white' else "Black"
                self.status_label.config(text=f"Game Over: {winner_text} Wins!", fg="#e74c3c")
        else:
            turn_text = "White" if self.board.current_turn == 'white' else "Black"
            current_player = self.player_white_id if self.board.current_turn == 'white' else self.player_black_id
            self.status_label.config(text=f"{current_player}'s Turn", fg="#3498db")
        
        # Update player status indicators (top and bottom of screen)
        if self.board.current_turn == 'white':  # White's turn
            self.white_status_label.config(fg="#2ecc71", text="● ACTIVE")  # Top panel - white active
            self.white_status_label_bottom.config(fg="#2ecc71", text="● ACTIVE")  # Bottom panel - white active
            self.black_status_label.config(fg="#95a5a6", text="●")  # Top panel - black inactive
            self.black_status_label_bottom.config(fg="#95a5a6", text="●")  # Bottom panel - black inactive
        else:  # Black's turn
            self.white_status_label.config(fg="#95a5a6", text="●")  # Top panel - white inactive
            self.white_status_label_bottom.config(fg="#95a5a6", text="●")  # Bottom panel - white inactive
            self.black_status_label.config(fg="#2ecc71", text="● ACTIVE")  # Top panel - black active
            self.black_status_label_bottom.config(fg="#2ecc71", text="● ACTIVE")  # Bottom panel - black active
        
        # Update player labels
        self.update_player_info()
    
    def update_player_info(self):
        """Update player information labels (top and bottom)"""
        self.white_player_label.config(text=self.player_white_id)
        self.white_player_label_bottom.config(text=self.player_white_id)
        self.black_player_label.config(text=self.player_black_id)
        self.black_player_label_bottom.config(text=self.player_black_id)
    
    def add_to_history(self, from_row, from_col, to_row, to_col):
        """Add move to history - removed since we don't have history panel anymore"""
        pass
    
    def show_instructions(self):
        """Show game instructions"""
        instructions = """
CHESS GAME INSTRUCTIONS

GAME MODES:
1. Player vs Computer (You play White)
   - You control the white pieces
   - Computer plays black

2. Computer vs Player (You play Black)
   - Computer plays white
   - You control the black pieces

3. Player vs Player
   - Two players take turns
   - Play on the same computer

4. Computer vs Computer
   - Watch two AIs play
   - Automatically plays moves

HOW TO PLAY:
• Click on a piece to select it
• Green squares show valid moves
• Click on a green square to move
• Click the same piece again to deselect

PIECE MOVEMENTS:
• Pawn: Moves forward 1 square (2 on first move), captures diagonally
• Rook: Moves horizontally or vertically any distance
• Knight: Moves in L-shape (2 squares one direction, 1 square perpendicular)
• Bishop: Moves diagonally any distance
• Queen: Moves any direction any distance
• King: Moves 1 square in any direction

OBJECTIVE:
• Checkmate the opponent's king
• Protect your own king from check

AI DIFFICULTY:
• Easy: Makes random moves
• Medium: Basic strategy
• Hard: Advanced minimax algorithm

CONTROLS:
• New Game: Start a fresh game
• Instructions: Show this help
• Change Mode: Switch game modes
        """
        
        messagebox.showinfo("Chess Game Instructions", instructions)

