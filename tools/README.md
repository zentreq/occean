# Tools

Run these offline checks from the repository root with Python 3 and Git.

```sh
python3 tools/check_public_tree.py
python3 tools/test_public_tree.py
python3 tools/packaging/test_release_assets.py
```

The tree check flags broken relative links, unpinned actions, empty placeholders, common credentials and restricted paths. Review rights, binary content and history separately.

[Packaging](packaging/) reproduces and checks [reviewed FM-1 assets](../releases/fm1-import/README.md). Publication requires the [release checklist](../docs/release-policy.md). Hardware qualification and recovery remain separate.
