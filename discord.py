import requests
import re
import asyncio
import platform
import os


async def check_invite(url, token):
    # Extract code from URL (e.g., "PHnEEWhSUG" from "https://discord.com/invite/PHnEEWhSUG")
    match = re.search(r'/invite/([a-zA-Z0-9]+)', url)
    if not match:
        return False
    code = match.group(1)

    api_url = f"https://discord.com/api/v10/invites/{code}"
    headers = {"Authorization": f"Bot {token}"}

    try:
        response = requests.get(api_url, headers=headers, timeout=5)
        if response.status_code == 404:
            print(f"Debug: Status code for {code}: {response.status_code}")  # Debug line
        return response.status_code == 200
    except requests.RequestException as e:
        print(f"Debug: Exception for {code}: {e}")  # Debug line
        return False


async def main(file_path, token):
    if not os.path.exists(file_path):
        print(f"File not found: {file_path}")
        return

    with open(file_path, 'r') as file:
        invites = [line.strip() for line in file if line.strip()]

    print(f"Loaded {len(invites)} invites from {file_path}")  # Debug line

    tasks = [check_invite(invite, token) for invite in invites]
    results = await asyncio.gather(*tasks)

    for invite, is_working in zip(invites, results):
        status = "Working" if is_working else "Not Working"
        print(f"{invite} - {status}")


if platform.system() == "Emscripten":
    asyncio.ensure_future(main(r"C:\Users\eyal\Downloads\50m.txt",
                               "MTQxOTM4MTMwNTQ4ODk2OTg3MA.GVAtu5.L3rpqmk99LNoKoi9gh3b5aPsV4mlHnYScW_TTc"))
else:
    if __name__ == "__main__":
        asyncio.run(main(r"C:\Users\eyal\Downloads\50m.txt",
                         "MTQxOTM4MTMwNTQ4ODk2OTg3MA.GVAtu5.L3rpqmk99LNoKoi9gh3b5aPsV4mlHnYScW_TTc"))