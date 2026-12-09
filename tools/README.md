# tools

Reviewed build, packaging and recovery tools; no flashing implementation yet.

Run `python3 tools/check_public_tree.py` from the repository root to check required policy files and flag tracked files that should not be published without review. The script is intentionally conservative and does not detect all secrets, rights issues, historical content or disguised binary files. It is not a substitute for manual publication review.

No hardware or firmware tooling has been implemented or qualified yet.
