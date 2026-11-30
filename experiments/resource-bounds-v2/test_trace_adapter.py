"""Check cache-page equivalence independently of simulator predictions."""

import unittest
from trace_adapter import BASE, VOCAB_SIZE, encode_block, encode_request


class AdapterTests(unittest.TestCase):
    def test_distinct_blocks_never_share_a_full_page(self):
        ids = [0, 1, BASE - 1, BASE, BASE + 1, 183299, BASE * BASE - 1]
        codes = [encode_block(i) for i in ids]
        self.assertEqual(len({tuple(c) for c in codes}), len(ids))
        self.assertTrue(all(len(c) == 512 for c in codes))
        self.assertTrue(all(0 <= t < VOCAB_SIZE for c in codes for t in c))

    def test_token_pages_match_hash_prefix_oracle(self):
        sequences = [[0, 1, 2], [0, 1, 3], [0, 4, 2], [5, 1, 2], [0, 1, 2]]
        for left in sequences:
            for right in sequences:
                expected = 0
                for a, b in zip(left, right):
                    if a != b:
                        break
                    expected += 1
                a = sum((encode_block(x) for x in left), [])
                b = sum((encode_block(x) for x in right), [])
                equal_tokens = 0
                for x, y in zip(a, b):
                    if x != y:
                        break
                    equal_tokens += 1
                self.assertEqual(equal_tokens // 512, expected)

    def test_tail_length_and_context_exclusion(self):
        row = {"input_length": 1027, "hash_ids": [0, 1, 2]}
        a = encode_request(row, 0, context_limit=1028)
        b = encode_request(row, 1, context_limit=1028)
        self.assertEqual(len(a["token_ids"]), 1027)
        self.assertEqual(a["token_ids"][:1024], b["token_ids"][:1024])
        self.assertNotEqual(a["token_ids"][1024:], b["token_ids"][1024:])
        excluded = encode_request(row, 0, context_limit=1027)
        self.assertEqual(excluded["status"], "excluded_context")
        self.assertNotIn("token_ids", excluded)

    def test_invalid_metadata_is_rejected(self):
        for row in [{"input_length": 513, "hash_ids": [0]},
                    {"input_length": True, "hash_ids": [0]},
                    {"input_length": 512, "hash_ids": [-1]},
                    {"input_length": 512, "hash_ids": [BASE * BASE]}]:
            with self.assertRaises(ValueError):
                encode_request(row, 0, context_limit=40960)

    def test_incompatible_cache_page_size_is_rejected(self):
        for size in [1, 128, 256, 1024, True]:
            with self.assertRaises(ValueError):
                encode_request({"input_length": 512, "hash_ids": [0]}, 0,
                               context_limit=40960, page_size=size)


if __name__ == "__main__":
    unittest.main()
