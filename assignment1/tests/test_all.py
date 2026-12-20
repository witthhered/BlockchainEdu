import os
import tempfile
import unittest
from crypto.sha256 import sha256, count_differing_bits
from blockchain.merkle import compute_merkle_root, get_merkle_proof, verify_merkle_proof
from blockchain.chain import Blockchain


class TestSHA256(unittest.TestCase):
    def test_empty_string(self):
        self.assertEqual(
            sha256(""),
            "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855",
        )

    def test_abc(self):
        self.assertEqual(
            sha256("abc"),
            "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad",
        )

    def test_determinism(self):
        self.assertEqual(sha256("Alice -> Bob: 30"), sha256("Alice -> Bob: 30"))

    def test_avalanche_effect(self):
        h1 = sha256("hello world")
        h2 = sha256("hello worle")
        diff_bits = count_differing_bits(h1, h2)
        self.assertGreater(diff_bits, 80)


class TestMerkleTree(unittest.TestCase):
    def test_single_record(self):
        self.assertEqual(compute_merkle_root(["a"]), sha256("a"))

    def test_two_records_vector(self):
        self.assertEqual(
            compute_merkle_root(["a", "b"]),
            "62af5c3cb8da3e4f25061e829ebeea5c7513c54949115b1acc225930a90154da",
        )

    def test_three_records_vector(self):
        self.assertEqual(
            compute_merkle_root(["a", "b", "c"]),
            "0bdf27bf7ec894ca7cadfe491ec1a3ece840f117989e8c5e9bd7086467bf6c38",
        )

    def test_merkle_proof_valid_and_invalid(self):
        records = ["a", "b", "c", "d", "e"]
        root = compute_merkle_root(records)
        for i, rec in enumerate(records):
            proof = get_merkle_proof(records, i)
            self.assertTrue(verify_merkle_proof(rec, proof, root))
            self.assertFalse(verify_merkle_proof(rec + "x", proof, root))


class TestBlockchain(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.NamedTemporaryFile(delete=False, suffix=".json")
        self.tmp.close()
        os.remove(self.tmp.name)
        self.chain = Blockchain(self.tmp.name)

    def tearDown(self):
        if os.path.exists(self.tmp.name):
            os.remove(self.tmp.name)

    def test_mining_and_verification(self):
        self.chain.add_record("Alice -> Bob: 30")
        self.chain.add_record("Bob -> Carol: 10")
        block = self.chain.mine("Miner1")
        self.assertTrue(block["hash"].startswith("00"))
        self.assertEqual(len(block["records"]), 3)
        self.assertEqual(block["records"][0], "reward -> Miner1: 50")

        valid, msg = self.chain.verify()
        self.assertTrue(valid)
        self.assertEqual(msg, "Blockchain is valid")

    def test_tampering_detection(self):
        self.chain.add_record("Alice -> Bob: 30")
        self.chain.mine("Miner1")
        self.chain.mine("Miner2")

        self.chain.blocks[1]["records"][1] = "Alice -> Bob: 3000"
        self.chain.save()

        valid, msg = self.chain.verify()
        self.assertFalse(valid)
        self.assertIn("Block 1", msg)


if __name__ == "__main__":
    unittest.main()