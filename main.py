# ------------------------------------
# 1. IMPORTS
# ------------------------------------
import random
from file_loading import load_data
from cleanup import cleanup
from initialization import init_population
from scoring import make_sub_matrix, score_msa
from crossover_operator import crossover
from mutation import mutate

# ------------------------------------
# 2. CONSTANTS
# ------------------------------------
SEED = 42			# Seed chosen for reproducibility
POP_SIZE = 10		# Amount of individuals to create
MAX_GAPS = 5		# Maximum number of leading gaps added during initialization

PROTEIN_GAP = -8	# Linear gap penalty, used with BLOSUM62
DNA_MATCH = 2		# Score for matching nucleotides
DNA_MISMATCH = -1	# Penalty for mismatching nucleotides
DNA_GAP = -2		# Linear gap penalty, used with match/mismatch

DNA_ALPHABET = "ACGT"
FASTA_FILE = "test_sequences.fa" # Input FASTA file located in the data/ folder

# ------------------------------------
# 3. HELPER_FUNCTIONS
# ------------------------------------
def is_dna(sequences: list[str]) -> bool:
	""" Checks if all sequences consist of DNA characters (A, C, G, T). """

	for seq in sequences:
		for char in seq.upper():
			if char not in DNA_ALPHABET:
				return False

	return True


# ------------------------------------
# 4. MAIN_FUNCTION
# ------------------------------------
def main():
	""" Run initialization, scoring, crossover, and mutation. """

	rng = random.Random(SEED) # random variable, initialized with set seed

	# Load sequences from the FASTA file
	sequences_dict = load_data(FASTA_FILE)
	sequences = list(sequences_dict.values())

	# Select the appropriate scoring approach for DNA or protein
	if is_dna(sequences):
		print("Sequence type: DNA")
		sub_matrix = make_sub_matrix(DNA_MATCH, DNA_MISMATCH, DNA_ALPHABET)
		gap_penalty = DNA_GAP
	else:
		print("Sequence type detected: Protein")
		sub_matrix = load_data("blosum62.mat")
		gap_penalty = PROTEIN_GAP

	# Generate and score the initial population
	population = init_population(sequences, POP_SIZE, MAX_GAPS, rng)

	for i in range(len(population)):
		score = score_msa(population[i], sub_matrix, gap_penalty)

		print("Individual:", i + 1)
		print("Score:", score)

	if len(population) < 2:
		print("Population must have at least 2 individuals for crossover. (Set POP_SIZE >=2º)")
		return

	# Select two parents and apply crossover (As of now we just use the first two individuals in our population)
	parent1 = population[0]
	parent2 = population[1]

	offspring1, offspring2 = crossover(parent1, parent2, rng)

	print("\nCrossover - Offspring 1")
	print("Score:", score_msa(offspring1, sub_matrix, gap_penalty))

	print("\nCrossover - Offspring 2")
	print("Score:", score_msa(offspring2, sub_matrix, gap_penalty))

	# Apply mutation to the first offspring for now
	mutated = mutate(offspring1, rng)

	print("\nMutation")
	print("Score:", score_msa(mutated, sub_matrix, gap_penalty))

	print("\nFinal alignment")
	for sequence in mutated:
		print("".join(sequence))

if __name__ == "__main__":
	main()