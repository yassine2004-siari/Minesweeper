import itertools
import random


class Minesweeper:
    """
    Minesweeper representation
    """

    def __init__(self, height=8, width=8, mines=8):
        self.height = height
        self.width = width
        self.mines = set()

        # Initialize an empty field with no mines
        self.board = [[False for _ in range(width)] for _ in range(height)]

        # Add mines randomly
        while len(self.mines) != mines:
            i = random.randrange(height)
            j = random.randrange(width)
            if not self.board[i][j]:
                self.mines.add((i, j))
                self.board[i][j] = True

        # Keep track of cells marked as mines
        self.mines_found = set()

    def print(self):
        for i in range(self.height):
            print("--" * self.width)
            for j in range(self.width):
                if self.board[i][j]:
                    print("X", end="")
                else:
                    print(" ", end="")
            print("--" * self.width)
        print()

    def is_mine(self, cell):
        i, j = cell
        return self.board[i][j]

    def nearby_mines(self, cell):
        count = 0
        for i in range(cell[0] - 1, cell[0] + 2):
            for j in range(cell[1] - 1, cell[1] + 2):
                if (i, j) == cell:
                    continue
                if 0 <= i < self.height and 0 <= j < self.width:
                    if self.board[i][j]:
                        count += 1
        return count

    def won(self):
        return self.mines_found == self.mines


class Sentence:
    """
    Logical statement about a Minesweeper game
    A sentence consists of a set of board cells, and a count of how many of those cells are mines.
    """

    def __init__(self, cells, count):
        self.cells = set(cells)
        self.count = count

    def __eq__(self, other):
        return self.cells == other.cells and self.count == other.count

    def __str__(self):
        return f"{self.cells} = {self.count}"

    def known_mines(self):
        """
        Returns the set of all cells in self.cells known to be mines.
        """
        if len(self.cells) == self.count and self.count > 0:
            return set(self.cells)
        return set()

    def known_safes(self):
        """
        Returns the set of all cells in self.cells known to be safe.
        """
        if self.count == 0:
            return set(self.cells)
        return set()

    def mark_mine(self, cell):
        """
        Updates internal knowledge representation given that
        a cell is known to be a mine.
        """
        if cell in self.cells:
            self.cells.remove(cell)
            self.count -= 1

    def mark_safe(self, cell):
        """
        Updates internal knowledge representation given that
        a cell is known to be safe.
        """
        if cell in self.cells:
            self.cells.remove(cell)


class MinesweeperAI:
    """
    Minesweeper game player
    """

    def __init__(self, height=8, width=8):
        self.height = height
        self.width = width

        # Keep track of which cells have been clicked
        self.moves_made = set()

        # Keep track of cells known to be safe or mines
        self.mines = set()
        self.safes = set()

        # Knowledge base of sentences
        self.knowledge = []

    def mark_mine(self, cell):
        """
        Marks a cell as a mine and updates all knowledge.
        """
        self.mines.add(cell)
        for sentence in self.knowledge:
            sentence.mark_mine(cell)

    def mark_safe(self, cell):
        """
        Marks a cell as safe and updates all knowledge.
        """
        self.safes.add(cell)
        for sentence in self.knowledge:
            sentence.mark_safe(cell)

    def add_knowledge(self, cell, count):
        """
        Called when the AI reveals a safe cell with a given count of nearby mines.
        """

        # 1. Mark cell as moved and safe
        self.moves_made.add(cell)
        self.mark_safe(cell)

        # 2. Determine all neighboring cells
        neighbors = set()
        i, j = cell
        for x in range(i - 1, i + 2):
            for y in range(j - 1, j + 2):
                if (x, y) == cell:
                    continue
                if 0 <= x < self.height and 0 <= y < self.width:
                    if (x, y) not in self.safes and (x, y) not in self.mines:
                        neighbors.add((x, y))

        # 3. Add new sentence to knowledge base
        self.knowledge.append(Sentence(neighbors, count))

        # 4. Update knowledge with any new safes/mines
        self.update_knowledge()

    def update_knowledge(self):
        """
        Go through knowledge base to mark new safes and mines
        and infer new sentences.
        """
        changed = True
        while changed:
            changed = False

            safes = set()
            mines = set()

            for sentence in self.knowledge:
                safes |= sentence.known_safes()
                mines |= sentence.known_mines()

            for cell in safes:
                if cell not in self.safes:
                    self.mark_safe(cell)
                    changed = True

            for cell in mines:
                if cell not in self.mines:
                    self.mark_mine(cell)
                    changed = True

            # Try inference
            new_sentences = []
            for s1 in self.knowledge:
                for s2 in self.knowledge:
                    if s1 != s2 and s1.cells.issubset(s2.cells):
                        new_cells = s2.cells - s1.cells
                        new_count = s2.count - s1.count
                        new_sentence = Sentence(new_cells, new_count)
                        if (
                            new_sentence not in self.knowledge
                            and len(new_cells) > 0
                        ):
                            new_sentences.append(new_sentence)

            if new_sentences:
                self.knowledge.extend(new_sentences)
                changed = True

            # Clean empty sentences
            self.knowledge = [s for s in self.knowledge if len(s.cells) > 0]

    def make_safe_move(self):
        """
        Returns a safe cell to choose on the Minesweeper board.
        """
        for move in self.safes:
            if move not in self.moves_made:
                return move
        return None

    def make_random_move(self):
        """
        Returns a random move to make on the Minesweeper board.
        """
        choices = [
            (i, j)
            for i in range(self.height)
            for j in range(self.width)
            if (i, j) not in self.moves_made and (i, j) not in self.mines
        ]
        if choices:
            return random.choice(choices)
        return None
