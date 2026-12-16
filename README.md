# Benchmark Radar mirror

[radar.anormalm.com](https://radar.anormalm.com/) is an independent noncommercial
snapshot of [Benchmark Radar](https://benchmark-radar.org/) by Koutian Wu and
contributors. For current results use the original site.

The complete [upstream source](https://github.com/ktwu01/benchmark-radar/tree/583fb75c0e78fce4a79625bcf86fd9106994ab79)
and the [official release workflow](https://github.com/ktwu01/benchmark-radar/blob/583fb75c0e78fce4a79625bcf86fd9106994ab79/.github/workflows/pages.yml)
describe the original build. This repository contains all mirror changes.
The UI and changes are [GNU AGPL-3.0-only](https://github.com/ktwu01/benchmark-radar/blob/583fb75c0e78fce4a79625bcf86fd9106994ab79/site/LICENSE).
See the [content licenses and notices](https://github.com/ktwu01/benchmark-radar/blob/583fb75c0e78fce4a79625bcf86fd9106994ab79/LICENSE-CONTENT.md)
for data, editorial content and third-party terms.

Use Python 3.11+, curl and an authenticated GitHub CLI. Run `python3 build.py`
while the pinned Pages artifact is available. For a refresh, review a new successful
upstream Pages release and update the pinned revision, run, artifact, digest and date
together. Expired or mismatched artifacts fail the build and leave the previous site
live. No upstream repository code executes during deployment. The mirror adds
attribution and a source page, disables the upstream analytics loader, keeps
canonical links to the original and requests no indexing.

To fit the Pages limit, the four largest JSON archives are gzip-compressed.
The build compares each decoded file with its input by SHA-256. The dashboard
decodes the files locally with DecompressionStream. All records remain available.
