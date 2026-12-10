
from algorithms import VERSIONS, detect

def demonstrate(a, b):
    p, s, category = detect(a, b)

    print("\nString A:", a)
    print("String B:", b)
    print("Common prefix:", p)
    print("Common suffix:", s)
    print("Classification:", category)

    print("\nEdit distance:")
    for version, algorithm in VERSIONS.items():
        print(f"{version}: {algorithm(a, b)}")

    print("\nRemaining strings:")
    print("A:", a[p:len(a) - s])
    print("B:", b[p:len(b) - s])

    original = len(a) * len(b)
    trimmed = (len(a) - p - s) * (len(b) - p - s)

    print("\nTraditional DP cells:", original)
    print("Adaptive DP cells:", trimmed)
    print(f"DP reduction: {(1 - trimmed / original) * 100:.2f}%")
    print("-" * 40)


demonstrate("ABChelloXYZ", "ABCworldXYZ")
demonstrate("ABCDE", "FGHIJ")
