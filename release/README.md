# Patch Release

The planned format is an xdelta (VCDIFF) patch, following Night Warriors
Deluxe. Select and document the exact target image components after source
intake and build verification. Publish verified patch packages as release
assets and keep them out of Git history.

Before release, document the expected input and output SHA-256 hashes, tested
patcher and version, application instructions, and which components the user
keeps from the original dump. Apply the finished package to a fresh copy of the
pinned source and compare the result with the verified build. Record emulator
and physical Saturn coverage, including the tested cartridge configurations.

Keep complete discs, tracks, BIOS files, and extracted assets out of the
release package. A build that needs separate local inputs must document their
provenance and exact hashes.
