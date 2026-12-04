#!/usr/bin/env bash
# Sanitized BTCPay Server launcher for macOS (Native Mainnet + PostgreSQL 16)
set -e

export DOTNET_ROOT="/opt/homebrew/opt/dotnet@10/libexec"
export PATH="/opt/homebrew/opt/dotnet@10/bin:/opt/homebrew/opt/postgresql@16/bin:$PATH"

cd "$HOME/btcpayserver/BTCPayServer"
dotnet run -c Release -- --network=mainnet \
  --cheatmode=false \
  --btcexplorerurl=http://127.0.0 \
  --postgres="User ID=postgres;Host=localhost;Port=5432;Database=btcpayserver" \
  --explorerpostgres="User ID=postgres;Host=localhost;Port=5432;Database=nbxplorer"
