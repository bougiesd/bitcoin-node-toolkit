# Bitcoin Core Node Toolkit & AI On-Chain Analyzer

A lightweight Python and C toolkit for interacting directly with a local **Bitcoin Core (`bitcoind`)** node via JSON-RPC and ZeroMQ (`ZMQ`).

## Scripts
- `analyzer.py`: Inspects the latest block, calculates total BTC volume, flags whale transactions (>= 50 BTC), and checks live mempool fees.
- `live_ai_monitor.py`: Listens to real-time `bitcoind` ZeroMQ block events and uses Google Gemini (`gemini-2.5-flash`) for plain-English briefings.
- `fee_monitor.py`: Tracks mempool congestion and triggers native macOS alerts when fees drop below your target (`sat/vB`).
- `solo_miner_demo.py`: Educational demonstration of `getblocktemplate`, coinbase construction, Merkle root calculation, and double-SHA256 header hashing.
- `sha256_benchmark.c`: Multi-threaded native C benchmark using Apple CommonCrypto hardware-accelerated SHA-256.

## Setup
```bash
python3 -m venv venv && source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```
