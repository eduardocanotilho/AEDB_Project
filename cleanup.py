# ------------------------------------
# 1. HELPER_FUNCTION
# ------------------------------------
def cleanup(msa: list[list[str]]) -> list[list[str]]:
	"""	Return a valid copy of an MSA by:
		1. Padding every row with '-' on the right so all rows have the same length.
		2. Removing the columns that contain only gaps. """

	padded_msa: list[list[str]] = [list(row) for row in msa]
	max_length: int = 0

	# Check whats the current max length of all rows
	for seq in padded_msa:
		row_len = len(seq)
		if row_len > max_length:
			max_length = row_len
 
	# Pad rows on the right so all rows have the same length
	for seq in padded_msa:
		while len(seq) < max_length:
			seq.append('-')

	# Track which columns are not only gaps
	clean_msa: list[int] = []
	for i in range(max_length):
		all_gaps = True
		for row in padded_msa:
			if row[i] != '-':
				all_gaps = False
				break
		if not all_gaps:
			clean_msa.append(i)

	return [[row[i] for i in clean_msa] for row in padded_msa]