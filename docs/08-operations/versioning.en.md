# Documentation and Product Versioning

## Current documentation baseline

The changelog contains historical snapshots `0.2.0-reconstructed`, `0.3.0-bilingual`, and `0.4.0-financial-design`. These labels describe documentation milestones, not a released software version. The current implementation-alignment update is recorded under `Unreleased` with its repository baseline commit.

## Release convention

When the application has a reviewed deployable release, use Semantic Versioning:

- MAJOR: incompatible public API or product behavior change.
- MINOR: backward-compatible feature.
- PATCH: backward-compatible fix.

Before the first stable release, use `0.x` and make the pre-release state explicit. Do not infer a production release from a merged main branch.

## Tags

Documentation tags and application releases must be distinct. Example:

```bash
git tag docs-v0.5.0
git push origin docs-v0.5.0
```

Create tags only after reviewing the committed content. Update both language-specific changelog files for meaningful changes.
