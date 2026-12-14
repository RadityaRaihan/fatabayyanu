"""Penelusuran fakta otomatis: tautan reverse image search, situs cek fakta Indonesia,
dan (opsional) Google Fact Check Tools API bila API key diisi."""

from __future__ import annotations

import logging
from urllib.parse import quote_plus

import httpx

from fatabayyanu.schemas import FactCheckClaim, FactCheckLink, MediaType

logger = logging.getLogger(__name__)

FACTCHECK_SITES = (
    ("TurnBackHoax (Mafindo)", "turnbackhoax.id"),
    ("CekFakta.com", "cekfakta.com"),
    ("Komdigi — Hoaks", "komdigi.go.id"),
)

REVERSE_IMAGE_TOOLS = (
    ("Google Lens", "https://lens.google.com/"),
    ("TinEye", "https://tineye.com/"),
    ("Yandex Gambar", "https://yandex.com/images/"),
    ("Bing Visual Search", "https://www.bing.com/visualsearch"),
)

GOOGLE_FACTCHECK_URL = "https://factchecktools.googleapis.com/v1alpha1/claims:search"


def build_links(media_type: MediaType, caption: str | None) -> list[FactCheckLink]:
    links: list[FactCheckLink] = []
    if media_type in (MediaType.IMAGE, MediaType.VIDEO):
        links += [FactCheckLink(label=f"🔎 {n} (unggah gambar/tangkapan layar)", url=u) for n, u in REVERSE_IMAGE_TOOLS]
    query = (caption or "").strip()
    if query:
        q = quote_plus(query[:150])
        links += [
            FactCheckLink(label=f"📰 Cari di {n}", url=f"https://www.google.com/search?q=site%3A{d}+{q}")
            for n, d in FACTCHECK_SITES
        ]
        links.append(FactCheckLink(label="🌐 Google Fact Check Explorer",
                                   url=f"https://toolbox.google.com/factcheck/explorer/search/{quote_plus(query[:150])};hl=id"))
    else:
        links += [FactCheckLink(label=f"📰 {n}", url=f"https://{d}/") for n, d in FACTCHECK_SITES[:2]]
    return links


def search_claims(query: str, api_key: str, timeout: float = 6.0) -> list[FactCheckClaim]:
    """Cari klaim yang pernah diperiksa (Google Fact Check Tools API). Gagal -> list kosong."""
    if not api_key or not query.strip():
        return []
    try:
        resp = httpx.get(
            GOOGLE_FACTCHECK_URL,
            params={"query": query[:200], "languageCode": "id", "pageSize": 5, "key": api_key},
            timeout=timeout,
        )
        resp.raise_for_status()
    except Exception as exc:
        logger.warning("Fact Check API gagal: %s", exc)
        return []
    claims: list[FactCheckClaim] = []
    for c in resp.json().get("claims", []):
        review = (c.get("claimReview") or [{}])[0]
        claims.append(
            FactCheckClaim(
                text=c.get("text", "")[:300],
                claimant=c.get("claimant"),
                rating=review.get("textualRating"),
                publisher=(review.get("publisher") or {}).get("name"),
                url=review.get("url"),
            )
        )
    return claims
