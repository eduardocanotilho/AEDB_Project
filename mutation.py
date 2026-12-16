# ------------------------------------
# 1. IMPORTS
# ------------------------------------
import random
from cleanup import cleanup

# ------------------------------------
# 2. HELPER_FUNCTIONS
# ------------------------------------
def gap_insertion(msa: list[list[str]], rng: random.Random) -> list[list[str]]:
	""" Insert a gap block of random size at a random position in one sequence. """
	new_msa = [list(row) for row in msa]

	# Select a random sequence, insertion index, and gap block size (1 to 3) 
	sequence_index = rng.randint(0, len(new_msa) - 1)
	position = rng.randint(0, len(new_msa[sequence_index]))
	gap_size = rng.randint(1, 3)

	# Insert the gap block into the chosen sequence
	new_msa[sequence_index][position:position] = ['-'] * gap_size

	return cleanup(new_msa)

def gap_deletion(msa: list[list[str]], rng: random.Random) -> list[list[str]]:
	""" Identify all contiguous gap blocks in a random sequence and delete one at random. """
	new_msa = [list(row) for row in msa]
	sequence_index = rng.randint(0, len(new_msa) - 1)

	gaps = []

	# Scan the sequence to find the start and end indices of all gap blocks
	i = 0
	while i < len(new_msa[sequence_index]):

		if new_msa[sequence_index][i] == '-':
			start = i
			while i < len(new_msa[sequence_index]) and new_msa[sequence_index][i] == '-':
				i += 1
			gaps.append((start, i))
	
		else:
			i += 1

	# Remove a randomly chosen gap block if at least one exists
	if len(gaps) > 0:
		start, end = rng.choice(gaps)
		del new_msa[sequence_index][start:end]

	return cleanup(new_msa)

def gap_increase(msa: list[list[str]], rng: random.Random) -> list[list[str]]:
	""" Increase the size of a randomly selected gap block in one sequence by one. """
	new_msa = [list(row) for row in msa]
	sequence_index = rng.randint(0, len(new_msa) - 1)

	gaps = []

	# Scan the selected sequence to find start and end indices of all gap blocks
	i = 0
	while i < len(new_msa[sequence_index]):

		if new_msa[sequence_index][i] == '-':
			start = i
			while i < len(new_msa[sequence_index]) and new_msa[sequence_index][i] == '-':
				i += 1
			gaps.append((start, i))

		else:
			i += 1

	# Pick a random gap block and insert one additional '-' at its starting index
	if len(gaps) > 0:
		start, _ = rng.choice(gaps)
		new_msa[sequence_index].insert(start, '-')
		return cleanup(new_msa)

	# Fall back to gap insertion if the selected sequence has no existing gaps
	return gap_insertion(msa, rng)

# ------------------------------------
# 3. MUTATION_FUNCTION
# ------------------------------------
def mutate(msa: list[list[str]], rng: random.Random) -> list[list[str]]:
	""" Apply a random mutation operator with equal chance"""
	choice = rng.random()

	if choice < 1 / 3:
		return gap_insertion(msa, rng)

	elif choice < 2 / 3:
		return gap_deletion(msa, rng)

	else:
		return gap_increase(msa, rng)
