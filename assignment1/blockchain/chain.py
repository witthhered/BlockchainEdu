import json
import os
import time
from blockchain.block import calculate_block_hash, create_block
from blockchain.merkle import compute_merkle_root


class Blockchain:
    def __init__(self, filepath="chain.json"):
        self.filepath = filepath
        self.blocks = []
        self.waiting_records = []
        self.load()

    def load(self):
        if not os.path.exists(self.filepath):
            genesis = create_block(
                index=0,
                timestamp=int(time.time()),
                prev_hash="0" * 64,
                miner="genesis",
                records=["Genesis block: Blockchain Assignment 1"],
                nonce=0,
            )
            self.blocks = [genesis]
            self.waiting_records = []
            self.save()
        else:
            with open(self.filepath, "r", encoding="utf-8") as f:
                data = json.load(f)
            self.blocks = data.get("blocks", [])
            self.waiting_records = data.get("waiting_records", [])

    def save(self):
        data = {
            "blocks": self.blocks,
            "waiting_records": self.waiting_records,
        }
        with open(self.filepath, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

    def add_record(self, record):
        self.load()
        self.waiting_records.append(record)
        self.save()

    def mine(self, miner_name):
        self.load()
        prev_block = self.blocks[-1]
        new_index = prev_block["header"]["index"] + 1
        prev_hash = prev_block["hash"]
        records = [f"reward -> {miner_name}: 50"] + list(self.waiting_records)
        merkle_root = compute_merkle_root(records)
        timestamp = int(time.time())

        nonce = 0
        while True:
            header = {
                "index": new_index,
                "timestamp": timestamp,
                "prev_hash": prev_hash,
                "merkle_root": merkle_root,
                "miner": miner_name,
                "nonce": nonce,
            }
            block_hash = calculate_block_hash(header)
            if block_hash.startswith("00"):
                break
            nonce += 1

        new_block = {
            "header": header,
            "hash": block_hash,
            "records": records,
        }
        self.blocks.append(new_block)
        self.waiting_records = []
        self.save()
        return new_block

    def verify(self):
        self.load()
        if not self.blocks:
            return False, "Blockchain empty"

        for i, block in enumerate(self.blocks):
            header = block["header"]
            if header["index"] != i:
                return False, f"Block {i}: wrong block index"

            if i > 0:
                prev_block = self.blocks[i - 1]
                if header["prev_hash"] != prev_block["hash"]:
                    return False, f"Block {i}: wrong previous block hash"

            expected_merkle = compute_merkle_root(block["records"])
            if header["merkle_root"] != expected_merkle:
                return False, f"Block {i}: wrong Merkle root"

            expected_hash = calculate_block_hash(header)
            if block["hash"] != expected_hash:
                return False, f"Block {i}: wrong block hash"

            if i > 0 and not block["hash"].startswith("00"):
                return False, f"Block {i}: invalid Proof of Work"

        return True, "Blockchain valid"