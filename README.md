# rpm-specs

Spec files for the [seaweed COPRs](https://copr.fedorainfracloud.org/coprs/seaweed/),
one project per package, built from source for Fedora on aarch64 and x86_64.

| Package | Install | Last build |
| --- | --- | --- |
| automatic-timezoned | `dnf copr enable seaweed/automatic-timezoned` | [![automatic-timezoned](https://copr.fedorainfracloud.org/coprs/seaweed/automatic-timezoned/package/automatic-timezoned/status_image/last_build.png)](https://copr.fedorainfracloud.org/coprs/seaweed/automatic-timezoned/package/automatic-timezoned/) |
| bluetui | `dnf copr enable seaweed/bluetui` | [![bluetui](https://copr.fedorainfracloud.org/coprs/seaweed/bluetui/package/bluetui/status_image/last_build.png)](https://copr.fedorainfracloud.org/coprs/seaweed/bluetui/package/bluetui/) |
| cclip | `dnf copr enable seaweed/cclip` | [![cclip](https://copr.fedorainfracloud.org/coprs/seaweed/cclip/package/cclip/status_image/last_build.png)](https://copr.fedorainfracloud.org/coprs/seaweed/cclip/package/cclip/) |
| fsel | `dnf copr enable seaweed/fsel` | [![fsel](https://copr.fedorainfracloud.org/coprs/seaweed/fsel/package/fsel/status_image/last_build.png)](https://copr.fedorainfracloud.org/coprs/seaweed/fsel/package/fsel/) |
| keepassxc | `dnf copr enable seaweed/keepassxc` | [![keepassxc](https://copr.fedorainfracloud.org/coprs/seaweed/keepassxc/package/keepassxc/status_image/last_build.png)](https://copr.fedorainfracloud.org/coprs/seaweed/keepassxc/package/keepassxc/) |
| lazygit | `dnf copr enable seaweed/lazygit` | [![lazygit](https://copr.fedorainfracloud.org/coprs/seaweed/lazygit/package/lazygit/status_image/last_build.png)](https://copr.fedorainfracloud.org/coprs/seaweed/lazygit/package/lazygit/) |
| llama-cpp | `dnf copr enable seaweed/llama-cpp` | [![llama-cpp](https://copr.fedorainfracloud.org/coprs/seaweed/llama-cpp/package/llama-cpp/status_image/last_build.png)](https://copr.fedorainfracloud.org/coprs/seaweed/llama-cpp/package/llama-cpp/) |
| lua-language-server | `dnf copr enable seaweed/lua-language-server` | [![lua-language-server](https://copr.fedorainfracloud.org/coprs/seaweed/lua-language-server/package/lua-language-server/status_image/last_build.png)](https://copr.fedorainfracloud.org/coprs/seaweed/lua-language-server/package/lua-language-server/) |
| opencode | `dnf copr enable seaweed/opencode` | [![opencode](https://copr.fedorainfracloud.org/coprs/seaweed/opencode/package/opencode/status_image/last_build.png)](https://copr.fedorainfracloud.org/coprs/seaweed/opencode/package/opencode/) |
| otter-launcher | `dnf copr enable seaweed/otter-launcher` | [![otter-launcher](https://copr.fedorainfracloud.org/coprs/seaweed/otter-launcher/package/otter-launcher/status_image/last_build.png)](https://copr.fedorainfracloud.org/coprs/seaweed/otter-launcher/package/otter-launcher/) |
| shuck | `dnf copr enable seaweed/shuck` | [![shuck](https://copr.fedorainfracloud.org/coprs/seaweed/shuck/package/shuck/status_image/last_build.png)](https://copr.fedorainfracloud.org/coprs/seaweed/shuck/package/shuck/) |
| siyuan | `dnf copr enable seaweed/siyuan` | [![siyuan](https://copr.fedorainfracloud.org/coprs/seaweed/siyuan/package/siyuan/status_image/last_build.png)](https://copr.fedorainfracloud.org/coprs/seaweed/siyuan/package/siyuan/) |
| starship | `dnf copr enable seaweed/starship` | [![starship](https://copr.fedorainfracloud.org/coprs/seaweed/starship/package/starship/status_image/last_build.png)](https://copr.fedorainfracloud.org/coprs/seaweed/starship/package/starship/) |
| tombi | `dnf copr enable seaweed/tombi` | [![tombi](https://copr.fedorainfracloud.org/coprs/seaweed/tombi/package/tombi/status_image/last_build.png)](https://copr.fedorainfracloud.org/coprs/seaweed/tombi/package/tombi/) |
| wlctl | `dnf copr enable seaweed/wlctl` | [![wlctl](https://copr.fedorainfracloud.org/coprs/seaweed/wlctl/package/wlctl/status_image/last_build.png)](https://copr.fedorainfracloud.org/coprs/seaweed/wlctl/package/wlctl/) |
| xdg-desktop-portal-termfilechooser | `dnf copr enable seaweed/xdg-desktop-portal-termfilechooser` | [![xdg-desktop-portal-termfilechooser](https://copr.fedorainfracloud.org/coprs/seaweed/xdg-desktop-portal-termfilechooser/package/xdg-desktop-portal-termfilechooser/status_image/last_build.png)](https://copr.fedorainfracloud.org/coprs/seaweed/xdg-desktop-portal-termfilechooser/package/xdg-desktop-portal-termfilechooser/) |
| yazi | `dnf copr enable seaweed/yazi` | [![yazi](https://copr.fedorainfracloud.org/coprs/seaweed/yazi/package/yazi/status_image/last_build.png)](https://copr.fedorainfracloud.org/coprs/seaweed/yazi/package/yazi/) |

Releases start at `0.1`, so a package Fedora ships itself replaces these.

## Updates

`.github/workflows/update.yml` runs `update.sh` daily. For every package in
`upstream.tsv` whose upstream has a newer GitHub release, it sets `Version`,
resets `Release` to `0.1`, adds a changelog entry and commits. After pushing,
it calls each bumped package's COPR custom webhook, listed one per line as
`<package> <url>` in the `COPR_WEBHOOKS` secret. Running the workflow by hand
with `rebuild` set to package names rebuilds those without a bump, and a push
to `main` rebuilds every package whose directory it changed.

COPR builds each package from this repository with the `make_srpm` method:
`.copr/Makefile` downloads the spec's sources and packs the SRPM.
