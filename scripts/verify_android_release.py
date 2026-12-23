"""Verify that both Android release artifacts contain renamed MediaVault classes."""
from pathlib import Path
import re
from struct import unpack_from
from zipfile import ZipFile
import sys

OUTPUT = Path(__file__).resolve().parents[1] / "android/app/build/outputs"


def class_names(dex):
    # Read class_defs, not arbitrary strings or references to external types.
    if not dex.startswith(b"dex\n"):
        raise ValueError("Invalid DEX header")
    strings = unpack_from("<I", dex, 60)[0]
    types = unpack_from("<I", dex, 68)[0]
    count, start = unpack_from("<II", dex, 96)
    for offset in range(start, start + count * 32, 32):
        type_id = unpack_from("<I", dex, offset)[0]
        string_id = unpack_from("<I", dex, types + 4 * type_id)[0]
        pos = unpack_from("<I", dex, strings + 4 * string_id)[0]
        while dex[pos] & 128:
            pos += 1
        pos += 1
        yield dex[pos:dex.index(b"\0", pos)]


def verify():
    mapping = (OUTPUT / "mapping/release/mapping.txt").read_text(encoding="utf-8")
    renamed = set()
    for original, target in re.findall(r"^(com\.dineshdevkota\.cinevault\.\S+) -> (\S+):$", mapping, re.M):
        if "$" not in original and original.split(".")[-1] != target.split(".")[-1]:
            renamed.add(("L" + target.replace(".", "/") + ";").encode())
    for pattern, prefix in [("apk/release/*.apk", ""), ("bundle/release/*.aab", "base/dex/")]:
        package, = OUTPUT.glob(pattern)
        with ZipFile(package) as archive:
            names = {name for entry in archive.namelist()
                     if re.fullmatch(prefix + r"classes[0-9]*\.dex", entry)
                     for name in class_names(archive.read(entry))}
        matches = len(renamed & names)
        if not matches:
            raise SystemExit(f"{package.name} has no verified renamed application classes")
        print(f"{package.name} contains {matches} renamed application classes")


def community_bundle():
    # Only produce a separate unsigned CI download. Never rewrite a signed AAB.
    source, = OUTPUT.glob("bundle/release/*.aab")
    target = OUTPUT / "community" / source.name
    target.parent.mkdir(exist_ok=True)
    mapping = "BUNDLE-METADATA/com.android.tools.build.obfuscation/proguard.map"
    with ZipFile(source) as bundle:
        if any(re.match(r"META-INF/.*\.(SF|RSA|DSA|EC)$", n, re.I) for n in bundle.namelist()):
            raise SystemExit("Refusing to repack a signed bundle")
        with ZipFile(target, "w") as public:
            for entry in bundle.infolist():
                if entry.filename != mapping:
                    public.writestr(entry, bundle.read(entry))
        with ZipFile(target) as public:
            if set(public.namelist()) != set(bundle.namelist()) - {mapping} or public.testzip():
                raise SystemExit("Invalid community bundle")


if __name__ == "__main__":
    verify()
    if sys.argv[1:] == ["--community"]:
        community_bundle()
