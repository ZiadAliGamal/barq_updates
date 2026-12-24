# Barq OS updates

An installed Barq OS looks here for its updates. **System updates** (Settings > System > System update) reads `updates.json`,
compares it with the running system and offers what is newer. The apps, files and accounts on the computer stay as they are,
and the version before stays in the boot menu.

- **Updates** replace the system, its kernel and its boot files.
- **Patches** are small fixes for one version. The next update has them built in.

Every package is signed with the key of whoever built the ISO. A computer only takes packages signed with the key it was
installed with, so nobody else can publish an update here that it would accept. **Keep that key safe: without it, installed
computers can't be updated any more.**

## Publishing

`scripts/build_barq_iso_vm.sh` makes the package next to the ISO. Then:

```sh
./add_release.py BarqOS-update-20270115-2140.tar --url https://…/BarqOS-update-20270115-2140.tar --notes notes.md
```

Upload the package to that address and push `updates.json` and `README.md`, in that order. A GitHub release takes files
under 2 GiB; a full update is close to that, so another host may be needed.

## Changelog
