"""
Chess Engine - Core game logic for chess
"""

class Piece:
    """Represents a chess piece"""
    def __init__(self, color, piece_type):
        self.color = color  # 'white' or 'black'
        self.piece_type = piece_type  # 'pawn', 'rook', 'knight', 'bishop', 'queen', 'king'
        self.has_moved = False
    
    def __repr__(self):
        symbols = {
            'white': {'pawn': '♙', 'rook': '♖', 'knight': '♘', 'bishop': '♗', 'queen': '♕', 'king': '♔'},
            'black': {'pawn': '♟', 'rook': '♜', 'knight': '♞', 'bishop': '♝', 'queen': '♛', 'king': '♚'}
        }
        return symbols[self.color][self.piece_type]
    
    def get_symbol(self):
        """Get Unicode symbol for the piece"""
        return self.__repr__()


class ChessBoard:
    """Chess board and game state"""
    
    def __init__(self):
        self.board = [[None for _ in range(8)] for _ in range(8)]  # 8x8 board initialized with None
        self.current_turn = 'white'  # White moves first in chess
        self.move_history = []  # Store all moves for history
        self.game_over = False  # Track if game has ended
        self.winner = None  # Store winner: 'white', 'black', or 'draw'
        self.setup_board()  # Place pieces in starting positions
    
    def setup_board(self):
        """Initialize the board with pieces in starting positions"""
        # Place pawns on row 1 (black) and row 6 (white)
        for col in range(8):  # Loop through all 8 columns
            self.board[1][col] = Piece('black', 'pawn')  # Black pawns on row 1
            self.board[6][col] = Piece('white', 'pawn')  # White pawns on row 6
        
        # Place other pieces in standard chess starting positions
        back_row = ['rook', 'knight', 'bishop', 'queen', 'king', 'bishop', 'knight', 'rook']  # Back row piece order
        for col in range(8):  # Loop through all 8 columns
            self.board[0][col] = Piece('black', back_row[col])  # Black pieces on row 0
            self.board[7][col] = Piece('white', back_row[col])  # White pieces on row 7
    
    def get_piece(self, row, col):
        """Get piece at given position"""
        if 0 <= row < 8 and 0 <= col < 8:
            return self.board[row][col]
        return None
    
    def is_valid_position(self, row, col):
        """Check if position is on the board"""
        return 0 <= row < 8 and 0 <= col < 8
    
    def get_valid_moves(self, row, col):
        """Get all valid moves for a piece at given position"""
        piece = self.get_piece(row, col)  # Get piece at the specified position
        if not piece or piece.color != self.current_turn:  # Check if piece exists and it's the correct turn
            return []  # Return empty list if invalid
        
        moves = []  # Initialize list to store possible moves
        
        # Get moves based on piece type
        if piece.piece_type == 'pawn':  # Pawn has special movement rules
            moves = self._get_pawn_moves(row, col, piece)
        elif piece.piece_type == 'rook':  # Rook moves horizontally and vertically
            moves = self._get_rook_moves(row, col, piece)
        elif piece.piece_type == 'knight':  # Knight moves in L-shape
            moves = self._get_knight_moves(row, col, piece)
        elif piece.piece_type == 'bishop':  # Bishop moves diagonally
            moves = self._get_bishop_moves(row, col, piece)
        elif piece.piece_type == 'queen':  # Queen combines rook and bishop moves
            moves = self._get_queen_moves(row, col, piece)
        elif piece.piece_type == 'king':  # King moves one square in any direction
            moves = self._get_king_moves(row, col, piece)
        
        # Filter out moves that would put own king in check
        valid_moves = []  # List for safe moves only
        for move in moves:  # Check each possible move
            if self._is_move_safe(row, col, move[0], move[1], piece):  # Verify move doesn't expose king
                valid_moves.append(move)  # Add safe move to valid list
        
        return valid_moves  # Return only safe moves
    
    def _get_pawn_moves(self, row, col, piece):
        """Get valid pawn moves"""
        moves = []  # List to store pawn moves
        direction = -1 if piece.color == 'white' else 1  # White moves up (decreasing row), black moves down
        start_row = 6 if piece.color == 'white' else 1  # Starting row for each color
        
        # Move forward one square (if square is empty)
        if self.is_valid_position(row + direction, col) and not self.get_piece(row + direction, col):
            moves.append((row + direction, col))  # Add single square forward move
            
            # Move forward two squares from starting position (if both squares are empty)
            if row == start_row and not self.get_piece(row + 2*direction, col):  # Check if on starting row
                moves.append((row + 2*direction, col))  # Add double square move
        
        # Capture diagonally (can only capture, not move forward diagonally)
        for dc in [-1, 1]:  # Check both diagonal directions (left and right)
            new_col = col + dc  # Calculate diagonal column
            if self.is_valid_position(row + direction, new_col):  # Check if position is valid
                target = self.get_piece(row + direction, new_col)  # Get piece at diagonal position
                if target and target.color != piece.color:  # Can capture opponent piece
                    moves.append((row + direction, new_col))  # Add capture move
        
        return moves  # Return all valid pawn moves
    
    def _get_rook_moves(self, row, col, piece):
        """Get valid rook moves"""
        moves = []  # List to store rook moves
        directions = [(0, 1), (0, -1), (1, 0), (-1, 0)]  # Right, left, down, up directions
        
        for dr, dc in directions:  # Check each direction
            for i in range(1, 8):  # Rook can move up to 7 squares in any direction
                new_row, new_col = row + dr*i, col + dc*i  # Calculate new position
                if not self.is_valid_position(new_row, new_col):  # Stop if off board
                    break
                target = self.get_piece(new_row, new_col)  # Get piece at new position
                if not target:  # Empty square, can move here
                    moves.append((new_row, new_col))
                elif target.color != piece.color:  # Can capture opponent piece
                    moves.append((new_row, new_col))  # Add capture move
                    break  # Stop after capture
                else:  # Own piece blocks the path
                    break  # Stop, can't move through own pieces
        
        return moves  # Return all valid rook moves
    
    def _get_knight_moves(self, row, col, piece):
        """Get valid knight moves"""
        moves = []  # List to store knight moves
        knight_moves = [(-2, -1), (-2, 1), (-1, -2), (-1, 2), (1, -2), (1, 2), (2, -1), (2, 1)]  # All 8 L-shape moves
        
        for dr, dc in knight_moves:  # Check each L-shape pattern
            new_row, new_col = row + dr, col + dc  # Calculate new position
            if self.is_valid_position(new_row, new_col):  # Check if position is on board
                target = self.get_piece(new_row, new_col)  # Get piece at destination
                if not target or target.color != piece.color:  # Can move to empty square or capture opponent
                    moves.append((new_row, new_col))  # Add valid knight move
        
        return moves  # Return all valid knight moves
    
    def _get_bishop_moves(self, row, col, piece):
        """Get valid bishop moves"""
        moves = []  # List to store bishop moves
        directions = [(1, 1), (1, -1), (-1, 1), (-1, -1)]  # Four diagonal directions
        
        for dr, dc in directions:  # Check each diagonal direction
            for i in range(1, 8):  # Bishop can move up to 7 squares diagonally
                new_row, new_col = row + dr*i, col + dc*i  # Calculate new position
                if not self.is_valid_position(new_row, new_col):  # Stop if off board
                    break
                target = self.get_piece(new_row, new_col)  # Get piece at new position
                if not target:  # Empty square, can move here
                    moves.append((new_row, new_col))
                elif target.color != piece.color:  # Can capture opponent piece
                    moves.append((new_row, new_col))  # Add capture move
                    break  # Stop after capture
                else:  # Own piece blocks the path
                    break  # Stop, can't move through own pieces
        
        return moves  # Return all valid bishop moves
    
    def _get_queen_moves(self, row, col, piece):
        """Get valid queen moves (combination of rook and bishop)"""
        return self._get_rook_moves(row, col, piece) + self._get_bishop_moves(row, col, piece)  # Queen = Rook + Bishop moves
    
    def _get_king_moves(self, row, col, piece):
        """Get valid king moves"""
        moves = []  # List to store king moves
        king_moves = [(-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0), (1, 1)]  # All 8 adjacent squares
        
        for dr, dc in king_moves:  # Check each adjacent square
            new_row, new_col = row + dr, col + dc  # Calculate new position
            if self.is_valid_position(new_row, new_col):  # Check if position is on board
                target = self.get_piece(new_row, new_col)  # Get piece at destination
                if not target or target.color != piece.color:  # Can move to empty square or capture opponent
                    moves.append((new_row, new_col))  # Add valid king move
        
        return moves  # Return all valid king moves
    
    def _is_move_safe(self, from_row, from_col, to_row, to_col, piece):
        """Check if a move would leave own king in check"""
        # Make the move temporarily to test if it's safe
        original_piece = self.board[to_row][to_col]  # Save piece at destination (might be captured)
        self.board[to_row][to_col] = piece  # Move piece to destination
        self.board[from_row][from_col] = None  # Clear original position
        
        # Find the king of the same color
        king_row, king_col = None, None  # Initialize king position
        for r in range(8):  # Search entire board
            for c in range(8):
                p = self.get_piece(r, c)  # Get piece at position
                if p and p.color == piece.color and p.piece_type == 'king':  # Found the king
                    king_row, king_col = r, c  # Store king position
                    break
            if king_row is not None:  # Stop searching if king found
                break
        
        # Check if king is in check after this move
        in_check = self._is_in_check(king_row, king_col, piece.color)  # Check if king is attacked
        
        # Undo the move (restore board to original state)
        self.board[from_row][from_col] = piece  # Restore piece to original position
        self.board[to_row][to_col] = original_piece  # Restore destination square
        
        return not in_check  # Return True if move is safe (king not in check)
    
    def _is_in_check(self, row, col, color):
        """Check if king at position is in check"""
        opponent_color = 'black' if color == 'white' else 'white'  # Determine opponent's color
        
        # Check all opponent pieces to see if any can attack the king
        for r in range(8):  # Search entire board
            for c in range(8):
                piece = self.get_piece(r, c)  # Get piece at position
                if piece and piece.color == opponent_color:  # Found opponent piece
                    # For pawns, only check diagonal attacks (captures), not forward moves
                    if piece.piece_type == 'pawn':
                        direction = -1 if piece.color == 'white' else 1  # Pawn direction
                        # Check diagonal captures only (pawns attack diagonally)
                        for dc in [-1, 1]:  # Left and right diagonals
                            attack_row = r + direction  # Calculate attack row
                            attack_col = c + dc  # Calculate attack column
                            if (attack_row, attack_col) == (row, col):  # If pawn can attack king
                                return True  # King is in check
                    else:
                        # Get moves for other pieces (rook, knight, bishop, queen, king)
                        temp_moves = []  # Temporary list for piece moves
                        if piece.piece_type == 'rook':  # Rook moves
                            temp_moves = self._get_rook_moves(r, c, piece)
                        elif piece.piece_type == 'knight':  # Knight moves
                            temp_moves = self._get_knight_moves(r, c, piece)
                        elif piece.piece_type == 'bishop':  # Bishop moves
                            temp_moves = self._get_bishop_moves(r, c, piece)
                        elif piece.piece_type == 'queen':  # Queen moves
                            temp_moves = self._get_queen_moves(r, c, piece)
                        elif piece.piece_type == 'king':  # King moves
                            temp_moves = self._get_king_moves(r, c, piece)
                        
                        if (row, col) in temp_moves:  # If piece can attack king's position
                            return True  # King is in check
        
        return False  # King is not in check
    
    def make_move(self, from_row, from_col, to_row, to_col, promotion_piece=None):
        """Make a move on the board"""
        piece = self.get_piece(from_row, from_col)  # Get piece at source position
        if not piece or piece.color != self.current_turn:  # Validate piece exists and correct turn
            return False  # Invalid move
        
        valid_moves = self.get_valid_moves(from_row, from_col)  # Get all valid moves for piece
        if (to_row, to_col) not in valid_moves:  # Check if destination is in valid moves
            return False  # Invalid move
        
        # Check if pawn promotion is needed (pawn reaches last rank)
        is_promotion = False  # Flag for promotion
        if piece.piece_type == 'pawn':  # Only pawns can promote
            if (piece.color == 'white' and to_row == 0) or (piece.color == 'black' and to_row == 7):  # Reached last rank
                is_promotion = True  # Promotion required
                if not promotion_piece:  # If no piece specified
                    promotion_piece = 'queen'  # Default to queen (most common choice)
        
        # Record the move in history
        captured = self.get_piece(to_row, to_col)  # Get captured piece (if any)
        self.move_history.append({  # Store move information
            'from': (from_row, from_col),  # Source position
            'to': (to_row, to_col),  # Destination position
            'piece': piece,  # Piece that moved
            'captured': captured,  # Captured piece (None if no capture)
            'promotion': promotion_piece if is_promotion else None  # Promotion piece if applicable
        })
        
        # Make the move on the board
        if is_promotion:  # Handle pawn promotion
            promoted_piece = Piece(piece.color, promotion_piece)  # Create new promoted piece
            promoted_piece.has_moved = True  # Mark as moved
            self.board[to_row][to_col] = promoted_piece  # Place promoted piece
        else:  # Normal move
            self.board[to_row][to_col] = piece  # Move piece to destination
            piece.has_moved = True  # Mark piece as moved (for castling, en passant rules)
        
        self.board[from_row][from_col] = None  # Clear source square
        
        # Switch turns and check for game end
        self.current_turn = 'black' if self.current_turn == 'white' else 'white'  # Alternate turns
        self._check_game_over()  # Check for checkmate or stalemate
        
        return True  # Move successful
    
    def needs_promotion(self, from_row, from_col, to_row, to_col):
        """Check if a move requires pawn promotion"""
        piece = self.get_piece(from_row, from_col)  # Get piece at source
        if piece and piece.piece_type == 'pawn':  # Check if it's a pawn
            if (piece.color == 'white' and to_row == 0) or (piece.color == 'black' and to_row == 7):  # Reached last rank
                return True  # Promotion needed
        return False  # No promotion needed
    
    def _check_game_over(self):
        """Check if game is over (checkmate or stalemate)"""
        # Check if current player has any valid moves
        has_valid_moves = False  # Flag to track if player can move
        king_pos = None  # Store king position
        
        for r in range(8):  # Search entire board
            for c in range(8):
                piece = self.get_piece(r, c)  # Get piece at position
                if piece and piece.color == self.current_turn:  # Found piece of current player
                    moves = self.get_valid_moves(r, c)  # Get valid moves for piece
                    if moves:  # If piece has valid moves
                        has_valid_moves = True  # Player can still move
                        break  # Stop searching
                    if piece.piece_type == 'king':  # Remember king position
                        king_pos = (r, c)  # Store king coordinates
        
        if not has_valid_moves:  # Player has no valid moves
            if king_pos and self._is_in_check(king_pos[0], king_pos[1], self.current_turn):  # King is in check
                # Checkmate - player loses
                self.game_over = True  # Game ended
                self.winner = 'black' if self.current_turn == 'white' else 'white'  # Opponent wins
            else:  # King not in check but no moves available
                # Stalemate - game is a draw
                self.game_over = True  # Game ended
                self.winner = 'draw'  # No winner
    
    def get_all_moves(self, color):
        """Get all possible moves for a color"""
        all_moves = []  # List to store all moves for the color
        for r in range(8):  # Search entire board
            for c in range(8):
                piece = self.get_piece(r, c)  # Get piece at position
                if piece and piece.color == color:  # Found piece of specified color
                    moves = self.get_valid_moves(r, c)  # Get valid moves for piece
                    for move in moves:  # Add each move to list
                        all_moves.append(((r, c), move))  # Store as (from_pos, to_pos) tuple
        return all_moves  # Return all possible moves
    
    def copy(self):
        """Create a deep copy of the board"""
        new_board = ChessBoard()  # Create new board instance
        new_board.board = [[None for _ in range(8)] for _ in range(8)]  # Initialize empty board
        for r in range(8):  # Copy all pieces
            for c in range(8):
                piece = self.board[r][c]  # Get piece from original board
                if piece:  # If square has a piece
                    new_piece = Piece(piece.color, piece.piece_type)  # Create new piece
                    new_piece.has_moved = piece.has_moved  # Copy move status
                    new_board.board[r][c] = new_piece  # Place piece on new board
        new_board.current_turn = self.current_turn  # Copy current turn
        new_board.game_over = self.game_over  # Copy game over status
        new_board.winner = self.winner  # Copy winner
        return new_board  # Return copied board

