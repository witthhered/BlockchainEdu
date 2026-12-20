from crypto.sha256 import sha256
from blockchain.merkle import compute_merkle_root


def calculate_block_hash(header):
    header_str = (
        f"{header['index']}|"
        f"{header['timestamp']}|"
        f"{header['prev_hash']}|"
        f"{header['merkle_root']}|"
        f"{header['miner']}|"
        f"{header['nonce']}"
    )
    return sha256(header_str)


def create_block(index, timestamp, prev_hash, miner, records, nonce=0):
    merkle_root = compute_merkle_root(records)
    header = {
        "index": index,
        "timestamp": timestamp,
        "prev_hash": prev_hash,
        "merkle_root": merkle_root,
        "miner": miner,
        "nonce": nonce,
    }
    block_hash = calculate_block_hash(header)
    return {
        "header": header,
        "hash": block_hash,
        "records": records,
    }
