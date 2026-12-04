# Self-Hosted BTCPay Server & NBXplorer Deployment (macOS Native)

Production-ready startup scripts and architecture notes for running **BTCPay Server** natively on macOS alongside **Bitcoin Core (`bitcoind`)**, **NBXplorer**, and **PostgreSQL 16**—eliminating Docker overhead and third-party payment processing fees.

## Architecture
- **Bitcoin Core (`bitcoind`)**: Full/pruned mainnet node providing JSON-RPC (`8332`) and ZeroMQ (`28332`).
- **PostgreSQL 16**: Dedicated local databases (`nbxplorer` and `btcpayserver`) on port `5432`.
- **NBXplorer (.NET 10)**: Real-time UTXO and address indexer listening on `127.0.0.1:24444`.
- **BTCPay Server (.NET 10)**: Self-hosted merchant checkout, invoicing, and watch-only (`xpub`/`zpub`) wallet processor.

## Usage
1. Export your local RPC credentials (never hardcode passwords):
   ```bash
   export BITCOIN_RPC_USER="your_rpc_user"
   export BITCOIN_RPC_PASSWORD="your_rpc_password"
   ```
2. Launch NBXplorer (`./start-nbxplorer.sh`) and BTCPay Server (`./start-btcpay.sh`) in separate terminal sessions.
