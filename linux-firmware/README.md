# PackageTracker / `linux-firmware`

The `linux-firmware` section contains formulae to build Linux firmware from [the upstream repository](https://git.kernel.org/pub/scm/linux/kernel/git/firmware/linux-firmware.git/).

Due to the size of the source archive, it is recommended to use a persistent working directory, such as `/usr/src/linux-firmware/linux-firmware-<section>`.

e.g. To build `linux-firmware-intel`@`20261124`:

```sh
EBS_SKIP_CLEANUP=true EBS_FORCE_DOWNLOAD=true EBS_RESUME="/usr/src/linux-firmware/linux-firmware-intel" ebs build linux-firmware/linux-firmware-intel/linux-firmware-intel-20261124.ebs
```
