# ------------------------------------
# 1. IMPORTS
# ------------------------------------
import random
from cleanup import cleanup

# ------------------------------------
# 2. HELPER FUNCTIONS
# ------------------------------------
def count_residues(sequence: list[str]) -> int:
	""" Count the number of non-gap characters (residues) in a sequence. """
	count = 0

	for char in sequence:
		if char != '-':
			count += 1

	return count


def index_at_residue(sequence: list[str], residues_count: int) -> int:
	""" Return the column index right after we find residues_count number of residues in a sequence. """
	index = 0
	count = 0

	# Advance through the sequence until the target number of non-gap residues is reached or sequence ends
	while index < len(sequence) and count < residues_count:
		if sequence[index] != '-':
			count += 1
		index += 1

	return index


def split_at(alignment: list[list[str]], residues_count: list[int]) -> tuple[list[list[str]], list[list[str]], list[int]]:
	""" Split each row of an alignment into left and right segments based on target residue counts. """
	left = []
	right = []
	residues = []

	# Find the exact column index in each row that preserves the required residue count
	for i in range(len(alignment)):
		index = index_at_residue(alignment[i], residues_count[i])

		# Slice the row into left and right pieces at that column index
		left.append(alignment[i][:index])
		right.append(alignment[i][index:])
		residues.append(count_residues(left[i]))

	return left, right, residues


def pad_alignment(alignment: list[list[str]], side: str) -> list[list[str]]:
	""" Pad alignment segments with gaps so all rows reach the maximum segment length. """
	max_length = max(len(sequence) for sequence in alignment)
	padded = []

	# Add missing gaps on the right ('r') for left halves or on the left ('l') for right halves
	for sequence in alignment:
		missing = max_length - len(sequence)

		if side == "r":
			padded.append(sequence + ['-'] * missing)
		elif side == "l":
			padded.append(['-'] * missing + sequence)

	return padded


def merge(left: list[list[str]], right: list[list[str]]) -> list[list[str]]:
	""" Concatenate matching left and right sequence segments. """
	merged = []

	for i in range(len(left)):
		merged.append(left[i] + right[i])

	return merged


# ------------------------------------
# 3. CROSSOVER FUNCTION
# ------------------------------------
def crossover(parent1: list[list[str]], parent2: list[list[str]], rng: random.Random) -> tuple[list[list[str]], list[list[str]]]:
	""" Combine two parent MSAs by splitting them at a matching point and swapping their halves to create two valid offspring. """
	# Ensure both parent alignments have uniform row lengths and no gap-only columns
	parent1 = cleanup(parent1)
	parent2 = cleanup(parent2)

	# Choose a random column to split in parent1
	split_column = rng.randint(0, len(parent1[0]))

	# Split parent1 at the chosen column
	left1 = []
	right1 = []

	for sequence in parent1:
		left1.append(sequence[:split_column])
		right1.append(sequence[split_column:])

	# Count the residues on the left side of parent1
	residues_left = []

	for sequence in left1:
		residues_left.append(count_residues(sequence))

	# Split parent2 at the corresponding residue positions
	left2, right2, _ = split_at(parent2, residues_left)

	# Pad the pieces before merging
	left2_padded = pad_alignment(left2, "r")
	right2_padded = pad_alignment(right2, "l")

	# Generate both offspring
	offspring1 = merge(left1, right2_padded)
	offspring2 = merge(left2_padded, right1)

	# Remove columns containing only gaps
	offspring1 = cleanup(offspring1)
	offspring2 = cleanup(offspring2)

	return offspring1, offspring2