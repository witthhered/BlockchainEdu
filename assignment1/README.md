# Blockchain Technologies 1: Assignment 1

## Project Structure
- `crypto/sha256.py` — from-scratch SHA-256 implementation and bit-difference helper.
- `blockchain/merkle.py` — Merkle tree root calculation, Merkle proof generation, and proof verification.
- `blockchain/block.py` — block header/body structure and block hashing.
- `blockchain/chain.py` — shared JSON storage, genesis block creation, Proof of Work mining, and full chain verification.
- `main.py` — interactive console client.
- `tests/test_all.py` — unit tests for SHA-256, Merkle tree, mining, and verification.
- `report/draft.md` — initial draft of explanations for the report.

## Hash Algorithm
SHA-256 implemented manually using bitwise operations without any built-in or external cryptographic libraries.

## How to Run
From the `assignment1` directory, run two clients in separate terminal windows sharing the same file:
powershell
python main.py Miner1 chain.json
python main.py Miner2 chain.json