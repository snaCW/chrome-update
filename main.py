import requests
import subprocess
import os
import sys
import asyncio
from typing import Tuple, Optional

LATEST_RELEASE_INFO_URL = "https://versionhistory.googleapis.com/v1/chrome/platforms/linux/channels/stable/versions"
DOWNLOAD_URL = "https://dl.google.com/linux/direct/google-chrome-stable_current_amd64.deb"
DIRECTORY = os.path.dirname(os.path.realpath(__file__))

async def get_latest_version() -> str:
    response = requests.get(LATEST_RELEASE_INFO_URL)
    data = response.json()
    
    # The first entry is the latest version
    latest_version = data["versions"][0]["version"]
    return latest_version

async def get_latest_version_size() -> Optional[int]:
    head = requests.head(DOWNLOAD_URL)
    file_size = head.headers.get("Content-Length")

    if file_size is not None:
        return int(file_size)
    
    return None

def get_installed_version() -> str:
    output = subprocess.check_output(["google-chrome", "--version"])
    return output.decode().strip().split()[-1]

def download_file(*, url: str, path: str):
    response = requests.get(url, stream=True)
    response.raise_for_status()

    with open(path, "wb") as f:
        for chunk in response.iter_content(chunk_size=8192):
            f.write(chunk)

    print(f"Downloaded to: {path}")

def is_update_required(latest: str, installed: str) -> bool:
    latest_trimmed = latest.rsplit('.', 1)[0]
    installed_trimmed = installed.rsplit('.', 1)[0]

    return latest_trimmed != installed_trimmed

def update(latest: str) -> None:
    latest = latest.replace('.', '-')
    latest_dir = os.path.join(DIRECTORY, f"google-chrome-stable_{latest}_amd64.deb")

    download_file(url=DOWNLOAD_URL, path=latest_dir)

    print("Installing...")
    subprocess.run(["sudo", "dpkg", "-i", latest_dir], check=True)

def finish(latest_trimmed: str, installed_trimmed: str) -> None:
    if latest_trimmed == installed_trimmed:
        print("No need to update...")
    else:
        google_chrome = "./google-chrome-stable_current_amd64.deb"
        if os.path.exists(google_chrome):
            

            os.remove(google_chrome)

        download_file(
            url=DOWNLOAD_URL,
            path=google_chrome
        )

        print("Installing...")
        subprocess.run(["sudo", "dpkg", "-i", google_chrome], check=True)

async def latest_data() -> Tuple[str, int | None]:
    latest, size = await asyncio.gather(*[
        get_latest_version(),
        get_latest_version_size()
    ])

    return (latest, size)

def only_versioning() -> None:
    latest = asyncio.run(get_latest_version())
    print(f"Installed: {latest}")
    print(f"Latest: {get_installed_version()}")

def main() -> None:
    if "--only-versioning" in sys.argv:
        only_versioning()
        return

    latest, size = asyncio.run(latest_data())
    installed = get_installed_version()

    print(f"Installed: {installed}")
    print(f"=> Latest: {latest}", end=" | ")
    
    if size is None:
        size = "Unprovided"
    else:
        size = size / 1024 / 1024 # MB
        size = f"{size:.1f} MB"

    print(f"Download size: {size}")

    if is_update_required(latest, installed):
        if input("Type y/N to continue: ").strip().lower() == 'y':
            print()
            update(latest)
    elif "--force-update" in sys.argv:
        update(latest)
    else:
        print()
        print("No need to update. If you want to force the update, use '--force-update'.")

if __name__ == '__main__':
    main()