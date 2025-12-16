"""
Chess AI - Computer opponent with different difficulty levels
"""

import random  # For random move selection
from chess_engine import ChessBoard  # Import board class

class ChessAI:
    """Chess AI with different difficulty levels"""
    
    def __init__(self, difficulty='medium'):
        """
        Initialize AI with difficulty level
        - 'easy': Random moves
        - 'medium': Basic evaluation with some lookahead
        - 'hard': Minimax with alpha-beta pruning
        """
        self.difficulty = difficulty  # Store difficulty level
        self.max_depth = {'easy': 1, 'medium': 2, 'hard': 3}[difficulty]  # Search depth for minimax
    
    def get_move(self, board):
        """Get the best move for the AI"""
        if self.difficulty == 'easy':  # Easy mode: random moves
            return self._get_random_move(board)
        elif self.difficulty == 'medium':  # Medium mode: basic evaluation
            return self._get_medium_move(board)
        else:  # hard mode: minimax algorithm
            return self._get_hard_move(board)
    
    def _get_random_move(self, board):
        """Easy: Return a random valid move"""
        moves = board.get_all_moves(board.current_turn)  # Get all possible moves
        if moves:  # If moves available
            return random.choice(moves)  # Return random move
        return None  # No moves available
    
    def _get_medium_move(self, board):
        """Medium: Return best move based on simple evaluation"""
        moves = board.get_all_moves(board.current_turn)  # Get all possible moves
        if not moves:  # No moves available
            return None
        
        best_moves = []  # List to store best moves
        best_score = float('-inf')  # Initialize with negative infinity
        
        for (from_pos, to_pos) in moves:  # Evaluate each possible move
            # Create a temporary board to evaluate the move
            temp_board = board.copy()  # Copy board to test move
            if temp_board.make_move(from_pos[0], from_pos[1], to_pos[0], to_pos[1]):  # Make move on copy
                # Evaluate the resulting position
                score = self._evaluate_board(temp_board)  # Get position score
                # Adjust score based on whose turn it is
                if board.current_turn == 'black':  # Black wants negative scores
                    score = -score  # Invert for black (minimizing player)
                
                # Add move-specific bonuses (captures, center control, etc.)
                score += self._evaluate_move(board, from_pos, to_pos)  # Add move bonuses
                
                if score > best_score:  # Found better move
                    best_score = score  # Update best score
                    best_moves = [(from_pos, to_pos)]  # Reset best moves list
                elif abs(score - best_score) < 0.1:  # Consider equal if very close (within 0.1)
                    best_moves.append((from_pos, to_pos))  # Add to best moves list
        
        # Return random move from best moves, or random move if all equal
        return random.choice(best_moves) if best_moves else random.choice(moves)  # Choose randomly from best
    
    def _get_hard_move(self, board):
        """Hard: Use minimax with alpha-beta pruning"""
        # Determine if we're maximizing (white) or minimizing (black)
        is_white = (board.current_turn == 'white')  # Check if playing as white
        _, best_move = self._minimax(board, self.max_depth, float('-inf'), float('inf'), is_white)  # Run minimax
        return best_move if best_move else self._get_random_move(board)  # Fallback to random if no move
    
    def _minimax(self, board, depth, alpha, beta, maximizing):
        """Minimax algorithm with alpha-beta pruning"""
        if depth == 0 or board.game_over:  # Reached max depth or game ended
            return self._evaluate_board(board), None  # Return board evaluation
        
        moves = board.get_all_moves(board.current_turn)  # Get all possible moves
        if not moves:  # No moves available
            return self._evaluate_board(board), None  # Return evaluation
        
        # Determine next player's perspective (alternate between maximizing and minimizing)
        next_maximizing = not maximizing  # Switch perspective for next level
        
        if maximizing:  # Maximizing player (white, wants high scores)
            max_eval = float('-inf')  # Start with worst possible score
            best_move = moves[0]  # Default to first move
            for (from_pos, to_pos) in moves:  # Try each move
                new_board = board.copy()  # Copy board for testing
                if new_board.make_move(from_pos[0], from_pos[1], to_pos[0], to_pos[1]):  # Make move
                    eval_score, _ = self._minimax(new_board, depth - 1, alpha, beta, next_maximizing)  # Recursive call
                    if eval_score > max_eval:  # Found better move
                        max_eval = eval_score  # Update best score
                        best_move = (from_pos, to_pos)  # Update best move
                    alpha = max(alpha, eval_score)  # Update alpha (best score for maximizing player)
                    if beta <= alpha:  # Alpha-beta pruning: can skip remaining moves
                        break  # Prune this branch
            return max_eval, best_move  # Return best evaluation and move
        else:  # Minimizing player (black, wants low scores)
            min_eval = float('inf')  # Start with best possible score
            best_move = moves[0]  # Default to first move
            for (from_pos, to_pos) in moves:  # Try each move
                new_board = board.copy()  # Copy board for testing
                if new_board.make_move(from_pos[0], from_pos[1], to_pos[0], to_pos[1]):  # Make move
                    eval_score, _ = self._minimax(new_board, depth - 1, alpha, beta, next_maximizing)  # Recursive call
                    if eval_score < min_eval:  # Found better move (lower is better)
                        min_eval = eval_score  # Update best score
                        best_move = (from_pos, to_pos)  # Update best move
                    beta = min(beta, eval_score)  # Update beta (best score for minimizing player)
                    if beta <= alpha:  # Alpha-beta pruning: can skip remaining moves
                        break  # Prune this branch
            return min_eval, best_move  # Return best evaluation and move
    
    def _evaluate_move(self, board, from_pos, to_pos):
        """Evaluate a single move"""
        piece = board.get_piece(from_pos[0], from_pos[1])  # Get moving piece
        target = board.get_piece(to_pos[0], to_pos[1])  # Get target piece (if any)
        
        score = 0  # Initialize score
        
        # Piece values (relative worth of pieces)
        piece_values = {'pawn': 1, 'knight': 3, 'bishop': 3, 'rook': 5, 'queen': 9, 'king': 100}
        
        # Capture value (bonus for capturing opponent pieces)
        if target:  # If capturing a piece
            score += piece_values.get(target.piece_type, 0) * 10  # Add value of captured piece (multiplied by 10)
        
        # Center control (bonus for controlling center squares)
        center_squares = [(3, 3), (3, 4), (4, 3), (4, 4)]  # Four center squares
        if to_pos in center_squares:  # If moving to center
            score += 2  # Add center control bonus
        
        # Piece development (bonus for developing pieces early)
        if not piece.has_moved and piece.piece_type in ['knight', 'bishop']:  # Undeveloped minor pieces
            score += 1  # Add development bonus
        
        return score  # Return move evaluation score
    
    def _evaluate_board(self, board):
        """Evaluate the entire board position"""
        if board.game_over:  # Game has ended
            if board.winner == 'black':  # Black won
                return -10000  # Very negative score (bad for white)
            elif board.winner == 'white':  # White won
                return 10000  # Very positive score (good for white)
            else:  # Draw
                return 0  # Neutral score
        
        # Piece values (material count)
        piece_values = {'pawn': 10, 'knight': 30, 'bishop': 30, 'rook': 50, 'queen': 90, 'king': 900}
        
        score = 0  # Initialize position score
        for r in range(8):  # Count material on board
            for c in range(8):
                piece = board.get_piece(r, c)  # Get piece at position
                if piece:  # If square has piece
                    value = piece_values.get(piece.piece_type, 0)  # Get piece value
                    if piece.color == 'white':  # White pieces add to score
                        score += value
                    else:  # Black pieces subtract from score
                        score -= value
        
        # Check evaluation (penalty for being in check)
        for r in range(8):  # Check if any king is in check
            for c in range(8):
                piece = board.get_piece(r, c)  # Get piece at position
                if piece and piece.piece_type == 'king':  # Found a king
                    if board._is_in_check(r, c, piece.color):  # King is in check
                        if piece.color == 'white':  # White king in check
                            score -= 50  # Penalty for white
                        else:  # Black king in check
                            score += 50  # Bonus for white (black penalty)
        
        return score  # Return overall position evaluation (positive = good for white)

