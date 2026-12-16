# ------------------------------------
# 1. IMPORTS
# ------------------------------------
import sys
import random
from file_loading import load_data
from initialization import init_population
from scoring import make_sub_matrix, score_msa
from crossover_operator import crossover
from mutation import mutate
from selection_operator import keep_best, select_parent

# ------------------------------------
# 2. CONSTANTS
# ------------------------------------
SEED = 42					# Seed set for reproducibility
POP_SIZE = 20				# Number of individuals per generation
MAX_GAPS = 5				# Maximum number of leading gaps added during initialization

MAX_GENERATIONS = 100		# Maximum number of generations before stopping
MAX_NO_IMPROVEMENT = 20		# Stop early if best score does not improve for this many generations
ELITE_FRACTION = 0.5		# Fraction of best individuals kept unchanged (best half)
SELECTION_SIZE = 3			# Number of individuals competing in each parent selection 
CROSSOVER_RATE = 0.8		# Probability of applying crossover to create a new individual
MUTATION_RATE = 0.3			# Probability of mutating a newly created individual

PROTEIN_GAP = -8			# Linear gap penalty, used with BLOSUM62
DNA_MATCH = 2				# Score for matching nucleotides
DNA_MISMATCH = -1			# Penalty for mismatching nucleotides
DNA_GAP = -2				# Linear gap penalty, used with match/mismatch

DNA_ALPHABET = "ACGT"				# Default alphabet for DNA sequences
DEFAULT_FASTA = "cytochromes.fa"	# Default FASTA file containing sequences to align
BLOSUM_FILE = "blosum62.mat"		# Default substitution matrix file for protein sequences
OUTPUT_FILE = "best_alignment.txt"	# Default output file for saving the best MSA alignment

# ------------------------------------
# 3. HELPER_FUNCTIONS
# ------------------------------------
def is_dna(sequences: list[str]) -> bool:
	""" Check if all sequences consist strictly of DNA characters (A, C, G, T). """

	for seq in sequences:
		for char in seq.upper():
			if char not in DNA_ALPHABET:
				return False

	return True


def evaluate_population(population: list[list[list[str]]], sub_matrix: dict, gap_penalty: int) -> list[int]:
	""" Compute the Sum-of-Pairs score for every individual in the population. """

	scores = []
	for individual in population:
		scores.append(score_msa(individual, sub_matrix, gap_penalty))

	return scores


def save_alignment(msa: list[list[str]], output_path: str) -> None:
	""" Write the best MSA alignment to a text file, one aligned sequence per line. """

	with open(output_path, "w") as handle:
		for row in msa:
			handle.write("".join(row) + "\n")


# ------------------------------------
# 4. GENETIC_ALGORITHM_FUNCTION
# ------------------------------------
def run_genetic_algorithm(sequences: list[str], sub_matrix: dict, gap_penalty: int, rng: random.Random) -> tuple[list[list[str]], int, int, int, str]:
	""" Evolve an MSA population using elitism, tournament selection, crossover, and mutation. """

	# Initialize and score first population
	population = init_population(sequences, POP_SIZE, MAX_GAPS, rng)
	scores = evaluate_population(population, sub_matrix, gap_penalty)

	# Track the best individual found across all generations
	best_idx = scores.index(max(scores))
	best_msa = [list(row) for row in population[best_idx]]
	best_score = scores[best_idx]
	initial_best_score = best_score

	generations_without_improvement = 0
	generation = 0
	stop_reason = "Reached maximum number of generations"

	# Main evolutionary loop
	while generation < MAX_GENERATIONS:
		generation += 1

		# Keep the top fraction of individuals unchanged
		next_population = keep_best(population, scores, ELITE_FRACTION)

		# Fill the remaining slots of the next generation with offspring
		while len(next_population) < POP_SIZE:
			parent1 = select_parent(population, scores, SELECTION_SIZE, rng)

			if rng.random() < CROSSOVER_RATE:
				parent2 = select_parent(population, scores, SELECTION_SIZE, rng)
				offspring1, offspring2 = crossover(parent1, parent2, rng)

				# Keep only the higher-scoring offspring from crossover
				score1 = score_msa(offspring1, sub_matrix, gap_penalty)
				score2 = score_msa(offspring2, sub_matrix, gap_penalty)
				child = offspring1 if score1 >= score2 else offspring2
			else:
				child = [list(row) for row in parent1]

			# Apply mutation with probability MUTATION_RATE
			if rng.random() < MUTATION_RATE:
				child = mutate(child, rng)

			next_population.append(child)

		# Replace old population and evaluate the new generation
		population = next_population
		scores = evaluate_population(population, sub_matrix, gap_penalty)

		# Check if a new global best MSA was found
		current_best_idx = scores.index(max(scores))
		current_best_score = scores[current_best_idx]

		if current_best_score > best_score:
			best_score = current_best_score
			best_msa = [list(row) for row in population[current_best_idx]]
			generations_without_improvement = 0
		else:
			generations_without_improvement += 1

		# Check early stopping criterion
		if generations_without_improvement >= MAX_NO_IMPROVEMENT:
			stop_reason = f"No improvement for {MAX_NO_IMPROVEMENT} consecutive generations"
			break

	return best_msa, best_score, initial_best_score, generation, stop_reason


# ------------------------------------
# 5. MAIN_FUNCTION
# ------------------------------------
def main():
	""" Load sequences, run the Genetic Algorithm, print statistics, and save the best alignment. """

	rng = random.Random(SEED)

	# Use the FASTA file passed via command line, or fall back to DEFAULT_FASTA
	fasta_file = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_FASTA
	output_file = sys.argv[2] if len(sys.argv) > 2 else OUTPUT_FILE

	# Load sequences from the FASTA file
	sequences_dict = load_data(fasta_file)
	if not sequences_dict:
		print(f"Could not load sequences from {fasta_file}.")
		return

	sequence_ids = list(sequences_dict.keys())
	sequences = list(sequences_dict.values())

	if len(sequences) < 2:
		print("At least 2 sequences are required for Multiple Sequence Alignment.")
		return

	# Select the appropriate substitution matrix and gap penalty for DNA or protein
	if is_dna(sequences):
		seq_type = "DNA"
		sub_matrix = make_sub_matrix(DNA_MATCH, DNA_MISMATCH, DNA_ALPHABET)
		gap_penalty = DNA_GAP
	else:
		seq_type = "Protein"
		sub_matrix = load_data(BLOSUM_FILE)
		if not sub_matrix:
			print(f"Could not load substitution matrix {BLOSUM_FILE}.")
			return
		gap_penalty = PROTEIN_GAP

	# Run the Genetic Algorithm
	best_msa, best_score, initial_best_score, generations, stop_reason = run_genetic_algorithm(
		sequences, sub_matrix, gap_penalty, rng)

	# Print summary statistics to console
	print(f"Input file: {fasta_file} ({seq_type}, {len(sequences)} sequences)")
	print(f"Initial best score: {initial_best_score}")
	print(f"Final best score:   {best_score} (improvement: {best_score - initial_best_score:+d})")
	print(f"Generations run:    {generations}")
	print(f"Stop reason:        {stop_reason}")
	print(f"Alignment saved to: {output_file}")

	# Save the best alignment to a text file
	save_alignment(best_msa, output_file)


if __name__ == "__main__":
	main()