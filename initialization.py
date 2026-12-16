# ------------------------------------
# 1. IMPORTS
# ------------------------------------
import random
from cleanup import cleanup

# ------------------------------------
# 2. INITIALIZATION_FUNCTION
# ------------------------------------
def init_population(sequences: list[str], pop_size: int, max_gaps: int, rng: random.Random) -> list[list[list[str]]]:
	""" Generate an initial population of random MSAs by adding a random amount of gaps to each sequence. """
	population: list[list[list[str]]] = []

	# Validate input parameters
	if pop_size < 1:
		print("pop_size must be at least 1.")
		return population
	if max_gaps < 0:
		print("max_gaps must be a positive number.")
		return population

	# Create pop_size random number of individuals
	for i in range(pop_size):
		individual = []

		# Prepend a random number of leading gaps to each sequence
		for sequence in sequences:
			leading_gaps = rng.randint(0, max_gaps)
			individual.append("-" * leading_gaps + sequence)

		# Pad sequences on the right and remove gap-only columns
		msa = cleanup(individual)
		population.append(msa)
	return population