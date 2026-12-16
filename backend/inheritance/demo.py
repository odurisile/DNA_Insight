import json
from .model import simulate
if __name__ == "__main__":
    print(json.dumps(simulate([["A"]*8,["B"]*8],[["C"]*8,["A"]*8],seed=12), indent=2))
