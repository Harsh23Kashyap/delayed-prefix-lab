"""Encode anonymized full blocks for page-512 simulator integration.

These are artificial token IDs, never reconstructed natural-language prompts.
Partial tails are request-specific because their token identity is unknown.
"""

BLOCK_SIZE = 512
TOKEN_OFFSET = 1024
VOCAB_SIZE = 151936
BASE = VOCAB_SIZE - TOKEN_OFFSET


def _integer(value, name, minimum=0):
    if isinstance(value, bool) or not isinstance(value, int) or value < minimum:
        raise ValueError(f"{name} must be an integer >= {minimum}")
    return value


def encode_block(identifier):
    identifier = _integer(identifier, "identifier")
    if identifier >= BASE * BASE:
        raise ValueError("identifier exceeds two-token encoding capacity")
    high, low = divmod(identifier, BASE)
    return [TOKEN_OFFSET + high, TOKEN_OFFSET + low] * (BLOCK_SIZE // 2)


def encode_request(row, request_index, *, context_limit, output_length=1, page_size=512):
    """Return a request or an explicit exclusion; never truncate to context."""
    if _integer(page_size, "page_size", 1) != BLOCK_SIZE:
        raise ValueError("Anonymized block encoding requires 512-token cache pages")
    index = _integer(request_index, "request_index")
    length = _integer(row["input_length"], "input_length", 1)
    limit = _integer(context_limit, "context_limit", 1)
    output = _integer(output_length, "output_length", 1)
    hashes = row["hash_ids"]
    if not isinstance(hashes, list) or len(hashes) != (length + 511) // 512:
        raise ValueError("hash_ids must cover exactly the declared input length")
    for identifier in hashes:
        _integer(identifier, "hash identifier")
        if identifier >= BASE * BASE:
            raise ValueError("hash identifier exceeds encoding capacity")
    if index >= BASE * BASE:
        raise ValueError("request index exceeds tail encoding capacity")
    if length + output > limit:
        return {"index": index, "status": "excluded_context", "input_length": length,
                "output_length": output, "context_limit": limit}
    full, tail = divmod(length, BLOCK_SIZE)
    tokens = []
    for identifier in hashes[:full]:
        tokens.extend(encode_block(identifier))
    if tail:
        # Token 1 is outside full-block codes; the following pair distinguishes
        # requests. Tails stay below one cache page and are never asserted equal.
        high, low = divmod(index, BASE)
        tokens.extend(([1, TOKEN_OFFSET + high, TOKEN_OFFSET + low] * 171)[:tail])
    return {"index": index, "status": "encoded", "input_length": length,
            "output_length": output, "token_ids": tokens,
            "full_blocks": full, "tail_length": tail,
            "required_page_size": BLOCK_SIZE}
