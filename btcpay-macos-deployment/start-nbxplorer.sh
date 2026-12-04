#!/usr/bin/env bash
# Sanitized NBXplorer launcher for macOS (Homebrew .NET 10 + PostgreSQL 16)
set -e

export DOTNET_ROOT="/opt/homebrew/opt/dotnet@10/libexec"
export PATH="/opt/homebrew/opt/dotnet@10/bin:/opt/homebrew/opt/postgresql@16/bin:$PATH"

: "${BITCOIN_RPC_USER:?Set BITCOIN_RPC_USER before running}"
: "${BITCOIN_RPC_PASSWORD:?Set BITCOIN_RPC_PASSWORD before running}"

cd "$HOME/NBXplorer/NBXplorer"
dotnet run -c Release -- --network=mainnet \
  --btcrpcurl=http://127.0.0.1:8332 \
  --btcrpcuser="$BITCOIN_RPC_USER" \
  --btcrpcpassword="$BITCOIN_RPC_PASSWORD" \
  --postgres="User ID=postgres;Host=localhost;Port=5432;Database=nbxplorer"
