# ------------------------------------
# 1. IMPORTS
# ------------------------------------
import random

# ------------------------------------
# 2. SELECTION_FUNCTIONS
# ------------------------------------
def keep_best(population: list[list[list[str]]], scores: list[int], elite_fraction: float) -> list[list[list[str]]]:
	""" Return copies of the top-scoring fraction of individuals to carry unchanged into the next generation. """

	# Pair each individual with its score and sort from highest to lowest score
	paired = list(zip(scores, population))
	paired.sort(key=lambda item: item[0], reverse=True)

	# Ensure at least 1 individual is kept when elite_fraction > 0
	num_best = int(len(population) * elite_fraction)
	if elite_fraction > 0 and num_best == 0:
		num_best = 1

	best_individuals = []
	for i in range(num_best):
		msa_copy = [list(row) for row in paired[i][1]]
		best_individuals.append(msa_copy)

	return best_individuals


def select_parent(population: list[list[list[str]]], scores: list[int], selection_size: int, rng: random.Random) -> list[list[str]]:
	""" Select one parent MSA by picking random candidates and returning the highest-scoring one. """

	# Make sure the selection size never exceeds the population size
	k = min(selection_size, len(population))
	candidate_indices = rng.sample(range(len(population)), k)

	# Find the candidate with the highest score
	best_index = candidate_indices[0]
	for idx in candidate_indices[1:]:
		if scores[idx] > scores[best_index]:
			best_index = idx

	return [list(row) for row in population[best_index]]