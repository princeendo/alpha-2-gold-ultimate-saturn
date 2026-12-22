import hashlib
from pathlib import Path
from zipfile import ZipFile

print("zip\tmember\tbytes\tcrc32\tsha256")
for path in sorted(Path("local/references/arcade").glob("sfa3*.zip")):
    print(
        path.name,
        "",
        path.stat().st_size,
        "",
        hashlib.sha256(path.read_bytes()).hexdigest(),
        sep="\t",
    )
    with ZipFile(path) as archive:
        for item in sorted(archive.infolist(), key=lambda i: i.filename):
            print(
                path.name,
                item.filename,
                item.file_size,
                f"{item.CRC:08x}",
                hashlib.sha256(archive.read(item)).hexdigest(),
                sep="\t",
            )
