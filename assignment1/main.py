import sys
from blockchain.chain import Blockchain
from blockchain.merkle import get_merkle_proof, verify_merkle_proof

author = "Abilmansur"


def print_header(miner, chain):
    chain.load()
    print("\n=== My Blockchain ===")
    print(f"Miner: {miner} | author: {author} | file: {chain.filepath} | blocks: {len(chain.blocks)}")
    print("1. Add a record")
    print("2. Show waiting records")
    print("3. Mine")
    print("4. Verify")
    print("5. Show blocks and block details")
    print("6. Check a record with a Merkle proof")
    print("0. Exit")


def main():
    if len(sys.argv) >= 2:
        miner = sys.argv[1]
    else:
        miner = input("Enter miner name: ").strip() or "Miner1"

    filepath = sys.argv[2] if len(sys.argv) >= 3 else "chain.json"
    chain = Blockchain(filepath)

    while True:
        print_header(miner, chain)
        choice = input("Choose an option: ").strip()

        if choice == "1":
            record = input("Enter record (e.g. Alice -> Bob: 30): ").strip()
            if record:
                chain.add_record(record)
                print("Record added to waiting list.")
            else:
                print("Record cannot be empty.")

        elif choice == "2":
            chain.load()
            if not chain.waiting_records:
                print("No waiting records.")
            else:
                print("Waiting records:")
                for idx, rec in enumerate(chain.waiting_records):
                    print(f"  [{idx}] {rec}")

        elif choice == "3":
            block = chain.mine(miner)
            h = block["header"]
            print(f"Block #{h['index']} mined!")
            print(f"  Records count: {len(block['records'])}")
            print(f"  Merkle root:   {h['merkle_root']}")
            print(f"  Nonce:         {h['nonce']}")
            print(f"  Block hash:    {block['hash']}")

        elif choice == "4":
            valid, message = chain.verify()
            print(message)

        elif choice == "5":
            chain.load()
            for block in chain.blocks:
                h = block["header"]
                print(f"\n--- Block #{h['index']} ---")
                print(f"  Timestamp:   {h['timestamp']}")
                print(f"  Miner:       {h['miner']}")
                print(f"  Prev hash:   {h['prev_hash']}")
                print(f"  Merkle root: {h['merkle_root']}")
                print(f"  Nonce:       {h['nonce']}")
                print(f"  Hash:        {block['hash']}")
                print(f"  Records ({len(block['records'])}):")
                for idx, rec in enumerate(block["records"]):
                    print(f"    [{idx}] {rec}")

        elif choice == "6":
            chain.load()
            try:
                block_idx = int(input("Enter block number: ").strip())
                block = chain.blocks[block_idx]
            except (ValueError, IndexError):
                print("Invalid block number.")
                continue

            print(f"Records in Block #{block_idx}:")
            for idx, rec in enumerate(block["records"]):
                print(f"  [{idx}] {rec}")

            try:
                rec_idx = int(input("Enter record index: ").strip())
                record = block["records"][rec_idx]
            except (ValueError, IndexError):
                print("Invalid record index.")
                continue

            proof = get_merkle_proof(block["records"], rec_idx)
            root = block["header"]["merkle_root"]
            is_valid = verify_merkle_proof(record, proof, root)

            print(f"Record: {record}")
            print("Merkle proof:")
            for step in proof:
                print(f"  ({step['position']}) {step['hash']}")
            print(f"Merkle root: {root}")
            print(f"Proof valid: {is_valid}")

        elif choice == "0":
            print("Goodbye.")
            break

        else:
            print("Unknown option.")


if __name__ == "__main__":
    main()