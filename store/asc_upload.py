"""Sends the App Store text and screenshots from store/listing.md and store/screenshots to App Store Connect.

Run by .github/workflows/app-store-listing.yml (the API key lives in GitHub secrets):
    python store/asc_upload.py inspect   # prints what is in App Store Connect now, changes nothing
    python store/asc_upload.py upload    # writes the text and replaces the 6.9-inch iPhone screenshots
    python store/asc_upload.py build 18  # selects that TestFlight build for the version being prepared

It never submits for review, never touches pricing, the age rating or App Privacy,
and never renames an app name that already exists.
"""
import hashlib
import os
import re
import sys
import time
from pathlib import Path

import jwt
import requests

ROOT = Path(__file__).resolve().parent.parent
API = "https://api.appstoreconnect.apple.com/v1"
BUNDLE = "ai.alshaye.afiati"
VERSION = "2.0"
LOCALES = {"ar-SA": ("Arabic", "ar"), "en-US": ("English", "en")}
DEFAULT_NAME = {"ar-SA": "عافيتي", "en-US": "Afiati"}
SITE = "https://afiati.alshaye.ai"
URLS = {
    "ar-SA": dict(privacy=f"{SITE}/privacy/", support=f"{SITE}/support/", marketing=f"{SITE}/"),
    "en-US": dict(privacy=f"{SITE}/en/privacy/", support=f"{SITE}/en/support/", marketing=f"{SITE}/en/"),
}
SCREENSHOT_TYPE = "APP_IPHONE_67"  # the 6.9-inch and 6.7-inch slot
EDITABLE = {"PREPARE_FOR_SUBMISSION", "DEVELOPER_REJECTED", "REJECTED", "METADATA_REJECTED", "INVALID_BINARY", "WAITING_FOR_REVIEW"}


def token():
    key = open(os.environ["ASC_KEY_FILE"]).read()
    now = int(time.time())
    return jwt.encode({"iss": os.environ["ASC_ISSUER_ID"], "iat": now, "exp": now + 1100, "aud": "appstoreconnect-v1"},
                      key, algorithm="ES256", headers={"kid": os.environ["ASC_KEY_ID"]})


SESSION = requests.Session()
SESSION.headers["Authorization"] = "Bearer " + token()


def call(method, path, body=None, params=None, ok=(200, 201, 204)):
    url = path if path.startswith("http") else API + path
    for attempt in range(4):
        r = SESSION.request(method, url, json=body, params=params, timeout=60)
        if r.status_code not in (429, 500, 502, 503, 504):
            break
        time.sleep(3 * (attempt + 1))
    if r.status_code not in ok:
        raise SystemExit(f"FAILED {method} {path}: {r.status_code} {r.text[:600]}")
    return r.json() if r.content else {}


def listing():
    """Fields per language from store/listing.md, plus the copyright and the review notes."""
    text = (ROOT / "store/listing.md").read_text(encoding="utf-8")
    out = {}
    for block in re.split(r"\n## ", text):
        heading = block.split("\n", 1)[0]
        locale = next((loc for loc, (word, _) in LOCALES.items() if heading.startswith(word)), None)
        if not locale:
            continue
        fields = {}
        for match in re.finditer(r"### (.+?)\n(.*?)(?=\n### |\n---|\Z)", block, re.S):
            fields[match.group(1).split(" ")[0].lower()] = match.group(2).strip()
        out[locale] = dict(subtitle=fields["subtitle"], promo=fields["promotional"], description=fields["description"], keywords=fields["keywords"])
    copyright_line = re.search(r"\*\*Copyright:\*\* (.+)", text).group(1).strip()
    notes_block = re.search(r"\*\*App Review notes\*\*.*?\n((?:  - .+\n?)+)", text).group(1)
    notes = "\n".join("- " + line.strip()[2:] for line in notes_block.strip().splitlines())
    return out, copyright_line, notes


def state():
    apps = call("GET", "/apps", params={"filter[bundleId]": BUNDLE})["data"]
    app = next(a for a in apps if a["attributes"]["bundleId"] == BUNDLE)
    infos = call("GET", f"/apps/{app['id']}/appInfos")["data"]
    info = next((i for i in infos if (i["attributes"].get("state") or i["attributes"].get("appStoreState")) in EDITABLE), infos[0])
    info_locs = call("GET", f"/appInfos/{info['id']}/appInfoLocalizations", params={"limit": 50})["data"]
    versions = call("GET", f"/apps/{app['id']}/appStoreVersions", params={"filter[platform]": "IOS", "limit": 20})["data"]
    return app, info, info_locs, versions


def inspect():
    app, info, info_locs, versions = state()
    a = app["attributes"]
    print("app:", a["name"], "| primary language:", a["primaryLocale"], "| sku:", a["sku"])
    print("app info state:", info["attributes"].get("state") or info["attributes"].get("appStoreState"))
    for loc in info_locs:
        l = loc["attributes"]
        print(f"  info {l['locale']}: name={l.get('name')!r} subtitle={l.get('subtitle')!r} privacy={l.get('privacyPolicyUrl')!r}")
    for v in versions:
        va = v["attributes"]
        attached = SESSION.get(f"{API}/appStoreVersions/{v['id']}/build", timeout=60)
        attached = (attached.json().get("data") or {}).get("attributes", {}).get("version") if attached.status_code == 200 else None
        print(f"version {va['versionString']}: {va.get('appStoreState')} build={attached} copyright={va.get('copyright')!r}")
        for loc in call("GET", f"/appStoreVersions/{v['id']}/appStoreVersionLocalizations", params={"limit": 50})["data"]:
            l = loc["attributes"]
            sets = call("GET", f"/appStoreVersionLocalizations/{loc['id']}/appScreenshotSets", params={"include": "appScreenshots", "limit": 50})
            counts = {s["attributes"]["screenshotDisplayType"]: len(s["relationships"]["appScreenshots"]["data"]) for s in sets["data"]}
            print(f"  {l['locale']}: description {len(l.get('description') or '')} chars, keywords {len(l.get('keywords') or '')} chars, screenshots {counts}")
    availability(app, versions)
    return app, info, info_locs, versions


def availability(app, versions):
    """Read only: release settings, countries and price. Explains an approved app that is not in the store."""
    root = API.rsplit("/v1", 1)[0]
    for v in versions:
        va = v["attributes"]
        print(f"release {va['versionString']}: type={va.get('releaseType')} earliest={va.get('earliestReleaseDate')} created={va.get('createdDate')}")
    r = SESSION.get(f"{API}/apps/{app['id']}/appAvailabilityV2", timeout=60)
    if r.status_code != 200:
        print("availability: not set", r.status_code, " ".join(r.text.split())[:500])
        old = SESSION.get(f"{API}/apps/{app['id']}/availableTerritories", params={"limit": 200}, timeout=60)
        print("available territories (old list):", old.status_code, len(old.json().get("data", [])) if old.status_code == 200 else " ".join(old.text.split())[:300])
    else:
        data = r.json()["data"]
        print("availability: new territories =", data["attributes"].get("availableInNewTerritories"))
        rows, url = [], f"{root}/v2/appAvailabilities/{data['id']}/territoryAvailabilities?limit=200"
        while url:
            page = SESSION.get(url, timeout=60)
            if page.status_code != 200:
                print("territories:", page.status_code, page.text[:200])
                break
            page = page.json()
            rows += page["data"]
            url = page.get("links", {}).get("next")
        on = [t for t in rows if t["attributes"].get("available")]
        print(f"territories: {len(on)} available of {len(rows)}")
        statuses = {}
        for t in rows:
            for status in t["attributes"].get("contentStatuses") or ["-"]:
                statuses[status] = statuses.get(status, 0) + 1
        print("content statuses:", statuses)
        for t in rows[:3]:
            print("  sample:", t["attributes"])
    r = SESSION.get(f"{API}/apps/{app['id']}/appPriceSchedule", params={"include": "manualPrices,baseTerritory"}, timeout=60)
    if r.status_code != 200:
        print("price: not set", r.status_code, r.text[:200])
    else:
        body = r.json()
        print("price: base territory =", ((body["data"].get("relationships") or {}).get("baseTerritory") or {}).get("data"), "| manual prices =", len([i for i in body.get("included", []) if i["type"] == "appPrices"]))


def upload_screenshot(set_id, path: Path):
    data = path.read_bytes()
    made = call("POST", "/appScreenshots", {"data": {"type": "appScreenshots", "attributes": {"fileName": path.name, "fileSize": len(data)},
                "relationships": {"appScreenshotSet": {"data": {"type": "appScreenshotSets", "id": set_id}}}}})["data"]
    for op in made["attributes"]["uploadOperations"]:
        headers = {h["name"]: h["value"] for h in op["requestHeaders"]}
        r = requests.request(op["method"], op["url"], headers=headers, data=data[op["offset"]:op["offset"] + op["length"]], timeout=120)
        if r.status_code not in (200, 201):
            raise SystemExit(f"FAILED uploading {path.name}: {r.status_code}")
    call("PATCH", f"/appScreenshots/{made['id']}", {"data": {"type": "appScreenshots", "id": made["id"],
         "attributes": {"uploaded": True, "sourceFileChecksum": hashlib.md5(data).hexdigest()}}})
    return made["id"]


def wait_processed(ids):
    pending = set(ids)
    for _ in range(60):
        for shot in list(pending):
            delivery = call("GET", f"/appScreenshots/{shot}")["data"]["attributes"]["assetDeliveryState"]
            if delivery["state"] == "COMPLETE":
                pending.discard(shot)
            elif delivery["state"] == "FAILED":
                raise SystemExit(f"FAILED processing screenshot {shot}: {delivery.get('errors')}")
        if not pending:
            return
        time.sleep(5)
    raise SystemExit(f"FAILED: {len(pending)} screenshots still processing after 5 minutes")


def upload():
    fields, copyright_line, notes = listing()
    app, info, info_locs, versions = inspect()
    print("--- uploading ---")

    # the version being prepared
    version = next((v for v in versions if v["attributes"].get("appStoreState") in EDITABLE), None)
    if version is None:
        if versions:
            raise SystemExit("FAILED: no editable version. States: " + ", ".join(v["attributes"].get("appStoreState") or "?" for v in versions))
        version = call("POST", "/appStoreVersions", {"data": {"type": "appStoreVersions", "attributes": {"platform": "IOS", "versionString": VERSION},
                       "relationships": {"app": {"data": {"type": "apps", "id": app["id"]}}}}})["data"]
        print("version created:", VERSION)
    attributes = {"copyright": copyright_line}
    if version["attributes"]["versionString"] != VERSION:
        attributes["versionString"] = VERSION
    call("PATCH", f"/appStoreVersions/{version['id']}", {"data": {"type": "appStoreVersions", "id": version["id"], "attributes": attributes}})
    print("version:", VERSION, "| copyright set")

    # categories
    call("PATCH", f"/appInfos/{info['id']}", {"data": {"type": "appInfos", "id": info["id"], "relationships": {
        "primaryCategory": {"data": {"type": "appCategories", "id": "MEDICAL"}},
        "secondaryCategory": {"data": {"type": "appCategories", "id": "HEALTH_AND_FITNESS"}}}}})
    print("categories: Medical, Health & Fitness")

    for locale, (_, folder) in LOCALES.items():
        f, urls = fields[locale], URLS[locale]
        # read both lists again for each language: adding a language on one side creates it on the other
        info_locs = call("GET", f"/appInfos/{info['id']}/appInfoLocalizations", params={"limit": 50})["data"]

        # name (only when the language is new), subtitle and privacy link
        existing = next((l for l in info_locs if l["attributes"]["locale"] == locale), None)
        info_attributes = {"subtitle": f["subtitle"], "privacyPolicyUrl": urls["privacy"]}
        if existing:
            call("PATCH", f"/appInfoLocalizations/{existing['id']}", {"data": {"type": "appInfoLocalizations", "id": existing["id"], "attributes": info_attributes}})
        else:
            call("POST", "/appInfoLocalizations", {"data": {"type": "appInfoLocalizations", "attributes": {"locale": locale, "name": DEFAULT_NAME[locale], **info_attributes},
                 "relationships": {"appInfo": {"data": {"type": "appInfos", "id": info["id"]}}}}})

        # description, keywords, promotional text, links
        text = {"description": f["description"], "keywords": f["keywords"], "promotionalText": f["promo"],
                "supportUrl": urls["support"], "marketingUrl": urls["marketing"]}
        version_locs = call("GET", f"/appStoreVersions/{version['id']}/appStoreVersionLocalizations", params={"limit": 50})["data"]
        loc = next((l for l in version_locs if l["attributes"]["locale"] == locale), None)
        if loc:
            call("PATCH", f"/appStoreVersionLocalizations/{loc['id']}", {"data": {"type": "appStoreVersionLocalizations", "id": loc["id"], "attributes": text}})
        else:
            loc = call("POST", "/appStoreVersionLocalizations", {"data": {"type": "appStoreVersionLocalizations", "attributes": {"locale": locale, **text},
                       "relationships": {"appStoreVersion": {"data": {"type": "appStoreVersions", "id": version["id"]}}}}})["data"]
        print(f"{locale}: text saved")

        # screenshots: replace the 6.9-inch set only
        sets = call("GET", f"/appStoreVersionLocalizations/{loc['id']}/appScreenshotSets", params={"include": "appScreenshots", "limit": 50})["data"]
        shot_set = next((s for s in sets if s["attributes"]["screenshotDisplayType"] == SCREENSHOT_TYPE), None)
        if shot_set:
            for old in shot_set["relationships"]["appScreenshots"]["data"]:
                call("DELETE", f"/appScreenshots/{old['id']}")
        else:
            shot_set = call("POST", "/appScreenshotSets", {"data": {"type": "appScreenshotSets", "attributes": {"screenshotDisplayType": SCREENSHOT_TYPE},
                            "relationships": {"appStoreVersionLocalization": {"data": {"type": "appStoreVersionLocalizations", "id": loc["id"]}}}}})["data"]
        files = sorted((ROOT / "store/screenshots" / folder).glob("*.png"))
        ids = [upload_screenshot(shot_set["id"], path) for path in files]
        wait_processed(ids)
        call("PATCH", f"/appScreenshotSets/{shot_set['id']}/relationships/appScreenshots", {"data": [{"type": "appScreenshots", "id": i} for i in ids]})
        print(f"{locale}: {len(ids)} screenshots uploaded")

    # notes for the reviewer (contact details stay as they are)
    review = SESSION.get(f"{API}/appStoreVersions/{version['id']}/appStoreReviewDetail", timeout=60)
    detail = review.json().get("data") if review.status_code == 200 else None
    review_attributes = {"notes": notes, "demoAccountRequired": False}
    if detail:
        call("PATCH", f"/appStoreReviewDetails/{detail['id']}", {"data": {"type": "appStoreReviewDetails", "id": detail["id"], "attributes": review_attributes}})
    else:
        call("POST", "/appStoreReviewDetails", {"data": {"type": "appStoreReviewDetails", "attributes": review_attributes,
             "relationships": {"appStoreVersion": {"data": {"type": "appStoreVersions", "id": version["id"]}}}}})
    print("review notes saved")
    print("--- result ---")
    inspect()


def select_build(number: str):
    app, _, _, versions = state()
    version = next((v for v in versions if v["attributes"].get("appStoreState") in EDITABLE), None)
    if version is None:
        raise SystemExit("FAILED: no editable version")
    builds = call("GET", "/builds", params={"filter[app]": app["id"], "filter[version]": number, "include": "preReleaseVersion", "limit": 10})
    marketing = {i["id"]: i["attributes"]["version"] for i in builds.get("included", []) if i["type"] == "preReleaseVersions"}
    wanted = version["attributes"]["versionString"]
    build = next((b for b in builds["data"] if marketing.get(b["relationships"]["preReleaseVersion"]["data"]["id"]) == wanted), None)
    if build is None:
        raise SystemExit(f"FAILED: build {number} of version {wanted} not found. Found: {[(b['attributes']['version'], marketing.get(b['relationships']['preReleaseVersion']['data']['id'])) for b in builds['data']]}")
    b = build["attributes"]
    print(f"build {b['version']}: {b['processingState']}, expired={b['expired']}, uploaded {b['uploadedDate']}, usesNonExemptEncryption={b.get('usesNonExemptEncryption')}")
    print("build details:", {k: v for k, v in b.items() if k not in ("iconAssetToken",)})
    if b["processingState"] != "VALID" or b["expired"]:
        raise SystemExit("FAILED: the build is not usable")
    if version["attributes"].get("appStoreState") == "WAITING_FOR_REVIEW":
        attached = call("GET", f"/appStoreVersions/{version['id']}/build").get("data")
        raise SystemExit(f"STOPPED: version {wanted} is already waiting for review with build {attached['attributes']['version'] if attached else 'none'}. Remove it from review first to change the build.")
    call("PATCH", f"/appStoreVersions/{version['id']}", {"data": {"type": "appStoreVersions", "id": version["id"],
         "relationships": {"build": {"data": {"type": "builds", "id": build["id"]}}}}})
    chosen = call("GET", f"/appStoreVersions/{version['id']}/build")["data"]
    print(f"version {wanted}: build {chosen['attributes']['version']} selected")


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "inspect"
    if mode == "upload":
        upload()
    elif mode == "build":
        select_build(sys.argv[2])
    else:
        inspect()
