# Workflow preview

Install Pillow and run these commands from the repository root.

```sh
python3 .github/animation/render_preview.py --scenes .github/animation/scenes --id skill-comparison --out assets/features
python3 .github/animation/render_preview.py --scenes .github/animation/scenes --id skill-comparison --social assets/social-preview.png
```

The preview shows the local [evidence audit](../../examples/service-desk-audit.md) and an illustrative Oria slide based on the [synthetic scorecard](../../examples/service-desk-scorecard.md). The README builder records hashes for the scene, renderer, GIF and social PNG in `preview-receipt.json`.

See the [asset notes](../../assets/README.md) for image provenance.
