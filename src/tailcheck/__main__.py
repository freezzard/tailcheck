import sys
from .agent import build_memo

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("usage: python -m tailcheck <solana-token-mint-address>")
        raise SystemExit(2)
    print(build_memo(sys.argv[1]))
