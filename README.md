# chrome-update

## Install

```bash
git clone https://github.com/snaCW/chrome-update.git
cd chrome-update
sudo +x install.sh
sudo ./install
```

The installation script creates a bash script in `/usr/local/bin` with the following name: `chrome-update`.

## Uninstall

```bash
sudo +x remove.sh
sudo ./remove
```

## Usage

```bash
chrome-update
```

### Options
- `--only-versioning`: Only prints the latest and the installed version. No update.
- `--force-update`: Downloads and installs the latest release no matter what.