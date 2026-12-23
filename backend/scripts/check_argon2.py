from statistics import median
from time import perf_counter

from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError
from argon2.low_level import Type


def main() -> None:
    hasher = PasswordHasher(
        time_cost=3,
        memory_cost=65536,
        parallelism=4,
        hash_len=32,
        salt_len=16,
        type=Type.ID,
    )

    password = "Example-Test-Password-2026"

    hash_times = []
    verify_times = []
    generated_hashes = []

    print("Argon2id benchmark")
    print("-" * 40)

    for _ in range(5):
        start = perf_counter()
        password_hash = hasher.hash(password)
        hash_times.append(perf_counter() - start)

        generated_hashes.append(password_hash)

        start = perf_counter()
        verified = hasher.verify(password_hash, password)
        verify_times.append(perf_counter() - start)

        assert verified is True

    print("Algorithm:", password_hash.split("$")[1])
    print("Parameters:", password_hash.split("$")[3])
    print(f"Median hashing time: {median(hash_times) * 1000:.2f} ms")
    print(f"Median verification time: {median(verify_times) * 1000:.2f} ms")

    unique_hashes = len(set(generated_hashes)) == 5

    print("Unique salted hashes:", unique_hashes)
    assert unique_hashes

    try:
        hasher.verify(password_hash, "IncorrectPassword")
    except VerifyMismatchError:
        print("Incorrect password rejected: True")
    else:
        raise AssertionError("Incorrect password was accepted")

    needs_rehash = hasher.check_needs_rehash(password_hash)

    print("Rehash required:", needs_rehash)
    assert not needs_rehash

    print("-" * 40)
    print("All Argon2id checks passed!")


if __name__ == "__main__":
    main()
