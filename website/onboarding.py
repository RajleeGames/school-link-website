"""Send approved-form data to Academy privately (never from browser JavaScript)."""

import hashlib
import hmac
import json
import time
from urllib.error import HTTPError, URLError
from urllib.parse import urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener

from django.conf import settings


class IntakeUnavailable(Exception):
    pass


class IntakeRejected(Exception):
    def __init__(self, errors):
        self.errors = errors


class NoRedirectHandler(HTTPRedirectHandler):
    def redirect_request(self, request, fp, code, msg, headers, newurl):
        return None


def submit_school_application(payload):
    url = settings.SCHOOLINK_ACADEMY_INTAKE_URL
    secret = settings.SCHOOLINK_WEBSITE_INTAKE_SECRET
    parsed = urlsplit(url)
    local_dev = settings.DEBUG and parsed.scheme == "http" and parsed.hostname in ("localhost", "127.0.0.1", "::1")
    if (not secret or parsed.scheme not in ("https", "http") or
            (parsed.scheme != "https" and not local_dev) or
            not parsed.hostname or parsed.username or parsed.password or parsed.query or parsed.fragment or
            not parsed.path.endswith("/integrations/website/applications/")):
        raise IntakeUnavailable("School registration has not been connected to Academy yet.")

    body = json.dumps(payload, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
    stamp = str(int(time.time()))
    signature = hmac.new(secret.encode("utf-8"), stamp.encode() + b"." + body, hashlib.sha256).hexdigest()
    req = Request(url, data=body, method="POST", headers={
        "Content-Type": "application/json", "X-SchoolLink-Timestamp": stamp,
        "X-SchoolLink-Signature": signature,
    })
    try:
        # A redirect must not forward our signed private request to another host.
        with build_opener(NoRedirectHandler).open(req, timeout=8) as response:
            if response.status != 201 or json.load(response).get("ok") is not True:
                raise IntakeUnavailable("Unable to confirm application receipt.")
    except HTTPError as exc:
        if exc.code == 422:
            try:
                raise IntakeRejected(json.load(exc).get("errors", {})) from exc
            except (ValueError, AttributeError):
                raise IntakeUnavailable("Invalid registration response.") from exc
        raise IntakeUnavailable("Registration service is unavailable. Please try again shortly.") from exc
    except (URLError, TimeoutError, ValueError, OSError) as exc:
        raise IntakeUnavailable("Registration service is unavailable. Please try again shortly.") from exc
