import os, zmq, requests
from datetime import datetime
from dotenv import load_dotenv
from google import genai

load_dotenv()
RPC_URL = os.getenv("BITCOIN_RPC_URL", "http://127.0.0.1:8332")
RPC_AUTH = (os.getenv("BITCOIN_RPC_USER", ""), os.getenv("BITCOIN_RPC_PASSWORD", ""))
ZMQ_HOST = os.getenv("BITCOIN_ZMQ_RAWBLOCK", "tcp://127.0.0.1:28332")
ai_client = genai.Client()

def rpc_call(method, params=None):
    res = requests.post(RPC_URL, auth=RPC_AUTH, json={"jsonrpc": "1.0", "id": "zmq", "method": method, "params": params or []}, timeout=30)
    res.raise_for_status()
    return res.json()["result"]

def summarize_latest_block():
    info = rpc_call("getblockchaininfo")
    if info.get("initialblockdownload"):
        print(f"Syncing ({info['blocks']:,}/{info['headers']:,})...")
        return
    block = rpc_call("getblock", [info["bestblockhash"], 2])
    mempool = rpc_call("getmempoolinfo")
    total_btc = sum(sum(v["value"] for v in tx["vout"]) for tx in block["tx"])
    whales = [sum(v["value"] for v in tx["vout"]) for tx in block["tx"] if sum(v["value"] for v in tx["vout"]) >= 100]
    stats = f"Block #{block['height']} | Txs: {len(block['tx'])} | Volume: {total_btc:,.2f} BTC | Whales: {len(whales)} | Mempool: {mempool['size']:,} txs"
    print(f"\n[{datetime.now().strftime('%H:%M:%S')}] {stats}")
    resp = ai_client.models.generate_content(model="gemini-2.5-flash", contents="Summarize this Bitcoin block in 2 concise sentences:\n" + stats)
    print("AI:", resp.text.strip())

if __name__ == "__main__":
    sock = zmq.Context().socket(zmq.SUB)
    sock.connect(ZMQ_HOST)
    sock.setsockopt_string(zmq.SUBSCRIBE, "rawblock")
    print(f"Listening on {ZMQ_HOST}...")
    while True:
        sock.recv_multipart()
        summarize_latest_block()
