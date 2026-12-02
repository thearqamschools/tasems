from django.conf import settings


def _asset_version():
    """Changes whenever the stylesheet or scripts change, so phones and Cloudflare never keep an old copy
    (2 Dec 2026: the staff app showed v38 pages with the old stylesheet)."""
    import hashlib
    from pathlib import Path

    digest = hashlib.sha1()
    for name in ("css/tasems.css", "js/tasems.js", "js/parents.js"):
        for folder in (Path(settings.BASE_DIR) / "static", Path(settings.STATIC_ROOT)):
            path = folder / name
            if path.exists():
                digest.update(path.read_bytes())
                break
    return digest.hexdigest()[:10]


ASSET_VERSION = _asset_version()


def demo(request):
    return {"DEMO_MODE": getattr(settings, "DEMO_MODE", False), "ASSET_V": ASSET_VERSION}
