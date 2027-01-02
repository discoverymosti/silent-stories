"""
Connect the Facebook Page + Instagram account - run by the "Connect Facebook & Instagram" workflow.

Needs these GitHub secrets:
  META_APP_ID, META_APP_SECRET   your Meta app (developers.facebook.com)
  META_USER_TOKEN                a user token from the Graph API Explorer with
                                 pages_show_list, pages_read_engagement, pages_manage_posts,
                                 instagram_basic, instagram_content_publish, business_management
Optional variable META_PAGE_NAME picks the page when you manage several.

It swaps the short-lived token for a long-lived one, takes the page token (which does not
expire), finds the Instagram account linked to the page, and saves page id, page token and
Instagram id as meta_token.enc, encrypted with META_APP_SECRET. Afterwards META_USER_TOKEN
can be deleted.
"""
import json
import os
import subprocess
import sys
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parent.parent
CHANNEL = os.getenv("CHANNEL", "main").strip().lower()
# each YouTube channel can post to its own Facebook Page + Instagram: the Tech channel's are kept apart
TOKEN_FILE = ROOT / "meta_token.enc" if CHANNEL == "main" else ROOT / "channels" / CHANNEL / "meta_token.enc"
GRAPH = f"https://graph.facebook.com/{os.getenv('META_GRAPH_VERSION', 'v23.0')}"


def get(path: str, **params) -> dict:
    r = requests.get(f"{GRAPH}/{path}", params=params, timeout=30)
    if r.status_code >= 400:
        sys.exit(f"Meta API {path} -> {r.status_code}: {r.text[:300]}")
    return r.json()


def diagnose(app_id: str, secret: str, user: str) -> None:
    """Explain a failed token exchange without printing any secret."""
    print("Checking the three Meta secrets (no values are shown):")
    print(f"  META_APP_ID: {app_id if app_id.isdigit() else 'not a number: copy the App ID again'}")
    hexy = len(secret) == 32 and all(c in "0123456789abcdef" for c in secret.lower())
    print(f"  META_APP_SECRET: {len(secret)} characters, "
          + ("looks like an App Secret" if hexy else
             "does NOT look like an App Secret (it should be 32 letters/digits from "
             "App settings -> Basic -> App Secret -> Show)"))
    r = requests.get(f"{GRAPH}/app", params={"access_token": user}, timeout=30)
    if r.status_code >= 400:
        print(f"  META_USER_TOKEN: not accepted by Facebook ({r.json().get('error', {}).get('message', r.text[:120])})."
              " Make a fresh one in the Graph API Explorer.")
        return
    tok_app = r.json()
    same = str(tok_app.get("id")) == app_id
    print(f"  META_USER_TOKEN: made for app '{tok_app.get('name')}' (id {tok_app.get('id')}): "
          + ("same app as META_APP_ID" if same else
             "a DIFFERENT app from META_APP_ID: in the Graph API Explorer pick AUTOFYT under "
             "'Meta App' before generating the token, or fix META_APP_ID"))
    if same and hexy:
        print("  App ID and token match, so the App Secret is the wrong one: on AUTOFYT's "
              "App settings -> Basic page click Show next to App Secret and copy it again "
              "(if it was reset, the old one stops working).")


NEEDED = ["pages_show_list", "pages_read_engagement", "pages_manage_posts",
          "instagram_basic", "instagram_content_publish", "business_management"]


def check_permissions(token: str, app_id: str, secret: str, page: dict, ig_id: str | None) -> bool:
    """Say plainly which permissions the token has, for this Page and Instagram account."""
    perms = get("me/permissions", access_token=token).get("data", [])
    granted = {p["permission"] for p in perms if p.get("status") == "granted"}
    declined = {p["permission"] for p in perms if p.get("status") == "declined"}
    # a permission can be granted for some Pages/Instagram accounts and not others
    dbg = get("debug_token", input_token=token, access_token=f"{app_id}|{secret}").get("data", {})
    targets = {g["scope"]: set(g.get("target_ids") or []) for g in dbg.get("granular_scopes", [])}
    ok = True
    print("Permissions on this token:")
    for name in NEEDED:
        if name in granted:
            ids = targets.get(name)
            target = ig_id if name.startswith("instagram") else page["id"]
            if ids and target and target not in ids and name != "business_management":
                what = "Instagram account" if name.startswith("instagram") else f"Page {page['name']}"
                print(f"  {name}: given, but NOT for the {what} - in the pop-up after "
                      "'Generate Access Token' choose 'Edit previous settings' and tick it")
                ok = False
            else:
                print(f"  {name}: OK")
        else:
            ok = False
            print(f"  {name}: MISSING" + (" (switched off in the pop-up)" if name in declined else
                  " (not on the token: add it in the Graph API Explorer; if it is not offered there, "
                  "add the use case to AUTOFYT first)"))
    return ok


def main() -> int:
    # pasted secrets often carry a stray space or line break: drop it
    app_id, secret = os.environ["META_APP_ID"].strip(), os.environ["META_APP_SECRET"].strip()
    user = os.environ["META_USER_TOKEN"].strip()
    r = requests.get(f"{GRAPH}/oauth/access_token", timeout=30,
                     params=dict(grant_type="fb_exchange_token", client_id=app_id,
                                 client_secret=secret, fb_exchange_token=user))
    if r.status_code >= 400:
        diagnose(app_id, secret, user)
        sys.exit(f"Meta API oauth/access_token -> {r.status_code}: {r.text[:300]}")
    long_user = r.json()["access_token"]
    print(f"::add-mask::{long_user}")
    pages = get("me/accounts", access_token=long_user, fields="id,name,access_token").get("data", [])
    for p in pages:
        print(f"::add-mask::{p['access_token']}")
    if not pages:
        sys.exit("No Facebook Pages found. The token needs pages_show_list and you must be a Page admin.")
    wanted = os.getenv("META_PAGE_NAME", "").strip().lower()
    print("Pages you manage: " + ", ".join(p["name"] for p in pages))
    page = next((p for p in pages if p["name"].lower() == wanted), pages[0] if len(pages) == 1 and not wanted else None)
    if page is None:  # never guess: the videos would go to the other channel's Page
        sys.exit("Not connected: several Pages, and none is named " + (repr(wanted) if wanted else "in the Page name setting")
                 + ". Set the Page name exactly as listed above and run this again.")
    r = requests.get(f"{GRAPH}/{page['id']}", timeout=30, params={
        "fields": "instagram_business_account{id,username}", "access_token": page["access_token"]})
    if r.status_code >= 400:
        print(f"Could not read Page {page['name']}: {r.json().get('error', {}).get('message', '')[:200]}")
        check_permissions(long_user, app_id, secret, page, None)
        sys.exit("Not connected: see the permissions above.")
    ig = r.json().get("instagram_business_account") or {}
    print(f"Connected Facebook Page: {page['name']} (id {page['id']})")
    print(f"Connected Instagram: @{ig['username']}" if ig else
          "No Instagram professional account is linked to this Page: Facebook only. "
          "Link one in Instagram -> Settings -> Account type and tools / Accounts Center.")
    if not check_permissions(long_user, app_id, secret, page, ig.get("id")):
        sys.exit("Not connected: the token lacks permissions listed above. Make a new META_USER_TOKEN "
                 "on graph.facebook.com with all six, then connect again.")
    data = json.dumps({"page_id": page["id"], "page_name": page["name"],
                       "page_token": page["access_token"], "ig_id": ig.get("id")}).encode()
    enc = subprocess.run(["openssl", "enc", "-aes-256-cbc", "-pbkdf2", "-salt", "-a",
                          "-pass", "env:META_APP_SECRET"], input=data, capture_output=True, check=True).stdout
    TOKEN_FILE.parent.mkdir(parents=True, exist_ok=True)
    TOKEN_FILE.write_bytes(enc)
    print(f"Saved encrypted credentials for the {CHANNEL} channel to {TOKEN_FILE.relative_to(ROOT)}. "
          "You can now delete the META_USER_TOKEN secret.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
