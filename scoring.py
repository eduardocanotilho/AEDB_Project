# ------------------------------------
# 1. HELPER_FUNCTIONS
# ------------------------------------
def make_sub_matrix(match: int, mismatch: int, alphabet: str) -> dict:
	""" BuildS a substitution matrix (dictionary) for a given alphabet. """

	sub_matrix = {}

	# Populate match and mismatch scores for every pair of characters
	for char1 in alphabet:
		sub_matrix[char1] = {}

		for char2 in alphabet:
			if char1 == char2:
				sub_matrix[char1][char2] = match
			else:
				sub_matrix[char1][char2] = mismatch

	return sub_matrix


def score_column(char1: str, char2: str, sub_matrix: dict, gap: int) -> int:
	""" Return the pairwise score between two aligned characters. """

	if char1 == "-" and char2 == "-": 							# Gap-gap pairs do not contribute to the score
		return 0
	elif char1 == "-" or char2 == "-":
		return gap
	elif char1 not in sub_matrix or char2 not in sub_matrix:	# For undefined letters (not in matrix) we defaulted to -1 (optional)
		return -1
	else:
		return sub_matrix[char1][char2]


# ------------------------------------
# 2. SCORE_FUNCTION
# ------------------------------------
def score_msa(msa: list[list[str]], sub_matrix: dict, gap: int) -> int:
	""" Compute the Sum-of-Pairs (SP) score across all columns and sequence pairs in an MSA. """
	total = 0
	
	# Go over each column and sum the scores of all unique sequence pairs
	for col in range(len(msa[0])):
		for i in range(len(msa)):
			for j in range(i + 1, len(msa)):
				total += score_column(msa[i][col], msa[j][col], sub_matrix, gap)

	return total