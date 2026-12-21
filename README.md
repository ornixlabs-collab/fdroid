# Ornix Labs · F-Droid repository

All Ornix Labs apps in one [F-Droid](https://f-droid.org) repository. Add it once and F-Droid keeps every app up to date.

In F-Droid, open **Settings → Repositories → +** and enter:

```
https://ornixlabs-collab.github.io/fdroid/repo?fingerprint=6EE1D2C2E2F3942D92E4B2A8EF7598556DC3ACB44E1909BBF2825389FE247D12
```

Or open the [repository page](https://ornixlabs-collab.github.io/fdroid/repo/) on your phone and scan its QR code. The fingerprint lets F-Droid check that the index really comes from here.

## Apps

| App | Source |
|---|---|
| Amal Muhasabah · আমল মুহাসাবাহ | [ornixlabs-collab/amal-muhasabah](https://github.com/ornixlabs-collab/amal-muhasabah) |

## How it works

[`.github/workflows/repo.yml`](.github/workflows/repo.yml) reads [`apps.txt`](apps.txt). For each app it downloads the APKs of the newest three GitHub Releases, takes the store listing from the app's `fastlane/metadata/android/` and its F-Droid fields from its `.fdroid.yml`, then builds one signed index and publishes it with GitHub Pages.

It runs when an app repo announces a release, every six hours, and by hand (**Actions → F-Droid repository → Run workflow**).

## Adding an app

1. In the app repo: publish signed release APKs as GitHub Release assets, keep the store listing in `fastlane/metadata/android/`, and add `.fdroid.yml` (categories, licence, author, links).
2. Optional, for instant updates: copy `announce-release.yml` from amal-muhasabah and give that repo the `FDROID_DISPATCH_TOKEN` secret.
3. Add a line `<application id> <owner/repo>` to `apps.txt`.

## Maintainer setup

The repository key signs the index only; each app keeps its own APK signing key. Keep a backup: a new key makes every user add the repository again.

- **Secrets** (Settings → Secrets and variables → Actions): `FDROID_KEYSTORE` (the keystore, base64), `FDROID_KEYSTORE_PASSWORD`, `FDROID_KEY_ALIAS`, `FDROID_KEY_PASSWORD`.
- **Pages** (Settings → Pages): Source **GitHub Actions**.
- `icon.png` is the repository's icon in F-Droid.
- [`site/build.py`](site/build.py) replaces fdroidserver's plain web page with the Ornix Labs page, at the site root and at `repo/`.
- [`brand/`](brand) holds the Ornix Labs logo files.
