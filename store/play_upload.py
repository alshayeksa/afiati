"""Sends the Google Play listing, images and the signed app bundle to Play Console.

Needs the service account key at native/android/play-key.json (outside git) and: pip install pyjwt cryptography requests
    python store/play_upload.py inspect            # prints what is in Play Console now, changes nothing
    python store/play_upload.py listing            # text, icon, feature graphic and phone screenshots (ar, en-US)
    python store/play_upload.py bundle <file.aab>  # uploads the bundle as a DRAFT release on the internal testing track
    python store/play_upload.py production <code>  # prepares an uploaded bundle as a DRAFT release on production

It never rolls a release out (drafts only), and never touches pricing, countries or the App content forms.
"""
import json
import re
import sys
import time
from pathlib import Path

import jwt
import requests

ROOT = Path(__file__).resolve().parent.parent
PACKAGE = "com.alshayeksa.afiati"
API = f"https://androidpublisher.googleapis.com/androidpublisher/v3/applications/{PACKAGE}"
UPLOAD = f"https://androidpublisher.googleapis.com/upload/androidpublisher/v3/applications/{PACKAGE}"
LANGUAGES = {"ar": ("Arabic", "ar", "عافيتي - أدويتي"), "en-US": ("English", "en", "Afiati")}
CONTACT = {"defaultLanguage": "ar", "contactEmail": "support@alshaye.ai", "contactWebsite": "https://afiati.alshaye.ai/"}
RELEASE_NOTES = "What's"


def session():
    key = json.loads((ROOT / "native/android/play-key.json").read_text(encoding="utf-8"))
    now = int(time.time())
    assertion = jwt.encode({"iss": key["client_email"], "scope": "https://www.googleapis.com/auth/androidpublisher",
                            "aud": "https://oauth2.googleapis.com/token", "iat": now, "exp": now + 3000}, key["private_key"], algorithm="RS256")
    r = requests.post("https://oauth2.googleapis.com/token", data={"grant_type": "urn:ietf:params:oauth:grant-type:jwt-bearer", "assertion": assertion}, timeout=60)
    if r.status_code != 200:
        raise SystemExit(f"FAILED sign-in: {r.status_code} {r.text[:300]}")
    s = requests.Session()
    s.headers["Authorization"] = "Bearer " + r.json()["access_token"]
    return s


S = session()


def call(method, url, ok=(200, 204), **kwargs):
    r = S.request(method, url, timeout=600, **kwargs)
    if r.status_code not in ok:
        raise SystemExit(f"FAILED {method} {url.split('/applications/')[-1]}: {r.status_code} {r.text[:700]}")
    return r.json() if r.content else {}


def listing():
    text = (ROOT / "store/listing.md").read_text(encoding="utf-8")
    out = {}
    for block in re.split(r"\n## ", text):
        heading = block.split("\n", 1)[0]
        language = next((lang for lang, (word, _, _) in LANGUAGES.items() if heading.startswith(word)), None)
        if not language:
            continue
        fields = {m.group(1).split(" ")[0].lower(): m.group(2).strip() for m in re.finditer(r"### (.+?)\n(.*?)(?=\n### |\n---|\Z)", block, re.S)}
        out[language] = dict(title=LANGUAGES[language][2], shortDescription=fields["short"], fullDescription=fields["description"], notes=fields["what's"])
    return out


def new_edit():
    return call("POST", f"{API}/edits")["id"]


def inspect():
    edit = new_edit()
    print("details:", call("GET", f"{API}/edits/{edit}/details"))
    for item in call("GET", f"{API}/edits/{edit}/listings").get("listings", []):
        counts = {kind: len(call("GET", f"{API}/edits/{edit}/listings/{item['language']}/{kind}").get("images", []))
                  for kind in ("icon", "featureGraphic", "phoneScreenshots")}
        print(f"listing {item['language']}: title={item.get('title')!r} short {len(item.get('shortDescription') or '')} chars, full {len(item.get('fullDescription') or '')} chars, images {counts}")
    for track in call("GET", f"{API}/edits/{edit}/tracks").get("tracks", []):
        for release in track.get("releases", []):
            print(f"track {track['track']}: {release.get('name')} codes={release.get('versionCodes')} status={release.get('status')}")
    bundles = call("GET", f"{API}/edits/{edit}/bundles").get("bundles", [])
    print("bundles:", [b["versionCode"] for b in bundles])
    call("DELETE", f"{API}/edits/{edit}")


def images(edit, language, kind, files):
    call("DELETE", f"{API}/edits/{edit}/listings/{language}/{kind}")
    for path in files:
        call("POST", f"{UPLOAD}/edits/{edit}/listings/{language}/{kind}", params={"uploadType": "media"},
             headers={"Content-Type": "image/png"}, data=path.read_bytes())


def upload_listing():
    edit = new_edit()
    call("PUT", f"{API}/edits/{edit}/details", json=CONTACT)
    play = ROOT / "store/screenshots/play"
    for language, fields in listing().items():
        folder = LANGUAGES[language][1]
        call("PUT", f"{API}/edits/{edit}/listings/{language}", json={"language": language, **{k: fields[k] for k in ("title", "shortDescription", "fullDescription")}})
        images(edit, language, "icon", [play / "icon-512.png"])
        images(edit, language, "featureGraphic", [play / f"feature-{folder}.png"])
        shots = sorted((play / folder).glob("*.png"))
        images(edit, language, "phoneScreenshots", shots)
        print(f"{language}: text, icon, feature graphic and {len(shots)} screenshots sent")
    call("POST", f"{API}/edits/{edit}:commit")
    print("listing saved")


def upload_bundle(path: Path):
    edit = new_edit()
    made = call("POST", f"{UPLOAD}/edits/{edit}/bundles", params={"uploadType": "media"},
                headers={"Content-Type": "application/octet-stream"}, data=path.read_bytes())
    code = made["versionCode"]
    notes = [{"language": language, "text": fields["notes"]} for language, fields in listing().items()]
    call("PUT", f"{API}/edits/{edit}/tracks/internal", json={"track": "internal", "releases": [
        {"name": f"2.0 ({code})", "versionCodes": [str(code)], "status": "draft", "releaseNotes": notes}]})
    call("POST", f"{API}/edits/{edit}:commit")
    print(f"bundle {code} saved as a draft release on internal testing")


def draft_production(code: str):
    edit = new_edit()
    notes = [{"language": language, "text": fields["notes"]} for language, fields in listing().items()]
    call("PUT", f"{API}/edits/{edit}/tracks/production", json={"track": "production", "releases": [
        {"name": f"2.0 ({code})", "versionCodes": [str(code)], "status": "draft", "releaseNotes": notes}]})
    call("POST", f"{API}/edits/{edit}:commit")
    print(f"bundle {code} saved as a draft release on production")


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "inspect"
    if mode == "listing":
        upload_listing()
    elif mode == "bundle":
        upload_bundle(Path(sys.argv[2]))
    elif mode == "production":
        draft_production(sys.argv[2])
    inspect()
