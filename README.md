# indago-blocklist

Public gambling domain blocklists published from [indago-rs](https://github.com/helscape/indago-rs).

This repository separates the blocklist into two tiers so you can pick the list that matches your existing DNS or ad blocker setup.

## Choose the right list

| Tier | Domains (current build) | Size (ABP / Domains / Hosts) | Contains upstream lists | Best for |
| --- | ---: | --- | --- | --- |
| Curated Indago | 3 | 358 B / 353 B / 375 B | No | Users who already subscribe to HaGeZi, TrustPositif, BlockListProject, or similar lists and want Indago-verified additions without heavy overlap. |
| Indago Full | 2,488,209 | 47.7 MiB / 40.6 MiB / 59.5 MiB | Yes | Users who want one gambling blocklist from Indago alone and do not subscribe to other gambling blocklists. |

### When to use Curated Indago

Use `curated/` if you already run HaGeZi Gambling, TrustPositif, BlockListProject, UT1, hostsVN, or another gambling blocklist. Curated Indago only holds domains verified and promoted directly through Indago (`live.txt`), so it stays small and avoids repeating millions of entries you already block.

Curated Indago is currently small because it only lists promotions verified inside Indago so far. It grows as operators review and promote newly detected domains.

### When to use Indago Full

Use `full/` if Indago is your only gambling blocklist and you want broad coverage in one subscription. Indago Full merges the aggregated upstream dataset from `indago-rs` with all Curated Indago entries, then normalizes, deduplicates, and sorts the output.

> [!WARNING]
> **Indago Full may contain duplicates with other blocklists.**
> Every file inside `full/` has zero internal duplicates, but the list aggregates public upstream lists including TrustPositif, HaGeZi, BlockListProject, UT1, hostsVN, BrigsLabs, JudolGuard, ACMA, StevenBlack, ShadowWhisperer, Sinfonietta, arfshl, and Citizen Lab. Subscribing to Indago Full alongside those lists will overlap, download more data, and increase memory use and reload time in AdGuard Home, Pi-hole, or uBlock Origin.

If you already subscribe to one or more of those upstream lists, use Curated Indago instead.

## Raw subscription URLs

### Curated Indago

- uBlock Origin / AdGuard / AdGuard Home (`||domain^`)
  `https://raw.githubusercontent.com/helscape/indago-blocklist/main/curated/abp.txt`
- Pi-hole / `/etc/hosts` (`0.0.0.0 domain`)
  `https://raw.githubusercontent.com/helscape/indago-blocklist/main/curated/hosts.txt`
- Plain domains (one domain per line)
  `https://raw.githubusercontent.com/helscape/indago-blocklist/main/curated/domains.txt`

### Indago Full

- uBlock Origin / AdGuard / AdGuard Home (`||domain^`, 47.7 MiB)
  `https://raw.githubusercontent.com/helscape/indago-blocklist/main/full/abp.txt`
- Pi-hole / `/etc/hosts` (`0.0.0.0 domain`, 59.5 MiB)
  `https://raw.githubusercontent.com/helscape/indago-blocklist/main/full/hosts.txt`
- Plain domains (one domain per line, 40.6 MiB)
  `https://raw.githubusercontent.com/helscape/indago-blocklist/main/full/domains.txt`

## Upstream sources in Indago Full

Indago Full currently builds from the aggregated `dataset/betting/domains.txt` produced by `indago-rs` (`dataset/betting/sources.json`), plus `dataset/blocklist/live.txt`.

Current upstream counts recorded in `sources_provenance.json` (`2026-12-27T21:16:02Z`) before cross-source deduplication:

- `trustpositif_gambling_id` (1,574,784)
- `hagezi_gambling` (750,934)
- `blocklistproject_gambling` (342,623)
- `trustpositif_gambling_v2` (340,499)
- `trustpositif_gambling_global` (304,752)
- `ut1_gambling` (95,180)
- `hostsvn_gambling_global` (66,190)
- `brigslabs_judol_id` (41,703)
- `trustpositif_gambling_au` (32,193)
- `judolguard_id` (26,492)
- `shadowwhisperer_gambling` (9,711)
- `stevenblack_gambling` (6,770)
- `hostsvn_gambling_vn` (4,080)
- `sinfonietta_gambling` (2,690)
- `acma_gambling_au` (1,853)
- `arfshl_gambling_id` (556)
- `citizenlab_gmb_*` across ID, MY, SG, TH, VN, and Global (100 combined)

Each source stays credited to its original maintainer. Indago Full only normalizes, merges, and removes duplicates within each output file.

## Rebuilding

Run `scripts/build.py` from a checkout of both repositories:

```bash
python3 scripts/build.py \
  --curated-source /path/to/indago-rs/dataset/blocklist/live.txt \
  --base-source /path/to/indago-rs/dataset/betting/domains.txt
```

Pass `--gzip` when building locally for `indago-rs serve` so `full/*.txt.gz` sidecars are written alongside the plain files for native `Content-Encoding: gzip` streaming without a reverse proxy. Keep `.gz` sidecars out of Git because GitHub raw already serves gzip transport automatically.

The script normalizes hostnames, removes comments and duplicates, sorts output alphabetically, and writes `curated/` and `full/` in all three formats with matching `Count` and `Last updated` headers.

Note for maintainers: `full/hosts.txt` is 59.5 MiB, which is below GitHub's 100 MiB file limit but above the 50 MiB advisory warning threshold. Avoid frequent commits of `full/` on normal history if repository size becomes an issue, or move `full/` snapshots to GitHub Releases or squashed pushes when automating updates.
