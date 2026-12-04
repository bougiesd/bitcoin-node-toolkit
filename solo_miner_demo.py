import os, time, struct, hashlib, requests
from dotenv import load_dotenv

load_dotenv()
RPC_URL = os.getenv("BITCOIN_RPC_URL", "http://127.0.0.1:8332")
RPC_AUTH = (os.getenv("BITCOIN_RPC_USER", ""), os.getenv("BITCOIN_RPC_PASSWORD", ""))
PAYOUT_ADDRESS = os.getenv("PAYOUT_ADDRESS", "")

def rpc_call(method, params=None):
    res = requests.post(RPC_URL, auth=RPC_AUTH, json={"jsonrpc": "1.0", "id": "miner", "method": method, "params": params or []}, timeout=30)
    res.raise_for_status()
    return res.json()["result"]

def double_sha256(b: bytes) -> bytes:
    return hashlib.sha256(hashlib.sha256(b).digest()).digest()

def encode_varint(n: int) -> bytes:
    if n < 0xfd: return bytes([n])
    if n <= 0xffff: return b"\xfd" + struct.pack("<H", n)
    if n <= 0xffffffff: return b"\xfe" + struct.pack("<I", n)
    return b"\xff" + struct.pack("<Q", n)

def run_demo():
    if not PAYOUT_ADDRESS:
        raise ValueError("Set PAYOUT_ADDRESS in .env")
    info = rpc_call("getblockchaininfo")
    if info.get("initialblockdownload"):
        print("Waiting for sync...")
        return
    spk = bytes.fromhex(rpc_call("getaddressinfo", [PAYOUT_ADDRESS])["scriptPubKey"])
    tmpl = rpc_call("getblocktemplate", [{"rules": ["segwit"]}])
    h_bytes = tmpl["height"].to_bytes((tmpl["height"].bit_length() + 7) // 8, "little")
    sig = bytes([len(h_bytes)]) + h_bytes + b"/Demo/"
    cb = struct.pack("<I", 1) + b"\x01" + b"\x00"*32 + b"\xff\xff\xff\xff" + encode_varint(len(sig)) + sig + b"\xff\xff\xff\xff\x01" + struct.pack("<Q", tmpl["coinbasevalue"]) + encode_varint(len(spk)) + spk + struct.pack("<I", 0)
    txs = [double_sha256(cb)] + [bytes.fromhex(t["hash"])[::-1] for t in tmpl["transactions"]]
    while len(txs) > 1:
        if len(txs) % 2: txs.append(txs[-1])
        txs = [double_sha256(txs[i] + txs[i+1]) for i in range(0, len(txs), 2)]
    prefix = struct.pack("<I", tmpl["version"]) + bytes.fromhex(tmpl["previousblockhash"])[::-1] + txs[0] + struct.pack("<I", tmpl["curtime"]) + bytes.fromhex(tmpl["bits"])[::-1]
    start = time.time()
    for nonce in range(1_000_000):
        double_sha256(prefix + struct.pack("<I", nonce))
    print(f"Hashed 1M headers in {time.time()-start:.2f}s")

if __name__ == "__main__":
    run_demo()
