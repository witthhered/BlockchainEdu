from crypto.sha256 import sha256


def compute_merkle_root(records):
    if not records:
        return sha256("")

    level = [sha256(r) for r in records]

    while len(level) > 1:
        if len(level) % 2 == 1:
            level.append(level[-1])
        next_level = []
        for i in range(0, len(level), 2):
            combined = level[i] + level[i + 1]
            next_level.append(sha256(combined))
        level = next_level

    return level[0]


def get_merkle_proof(records, target_index):
    if target_index < 0 or target_index >= len(records):
        raise IndexError("Record index out of range")

    level = [sha256(r) for r in records]
    proof = []
    idx = target_index

    while len(level) > 1:
        if len(level) % 2 == 1:
            level.append(level[-1])

        if idx % 2 == 0:
            sibling_hash = level[idx + 1]
            proof.append({"hash": sibling_hash, "position": "right"})
        else:
            sibling_hash = level[idx - 1]
            proof.append({"hash": sibling_hash, "position": "left"})

        next_level = []
        for i in range(0, len(level), 2):
            next_level.append(sha256(level[i] + level[i + 1]))

        level = next_level
        idx //= 2

    return proof


def verify_merkle_proof(record, proof, expected_root):
    current_hash = sha256(record)

    for step in proof:
        if step["position"] == "left":
            current_hash = sha256(step["hash"] + current_hash)
        else:
            current_hash = sha256(current_hash + step["hash"])

    return current_hash == expected_root