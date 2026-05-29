"""Mapping from PmWiki namespaces to human media types.

TVTropes work pages live under a namespace that encodes the medium
(``Film/...``, ``Literature/...``).  This table lets us tag a :class:`Work`
with a media type even when the example was not foldered.
"""
from __future__ import annotations

NAMESPACE_MEDIA = {
    "Film": "Film",
    "Series": "Live-Action TV",
    "WesternAnimation": "Western Animation",
    "Animation": "Asian Animation",
    "Anime": "Anime & Manga",
    "Manga": "Anime & Manga",
    "Literature": "Literature",
    "ComicBook": "Comic Books",
    "ComicStrip": "Comic Strips",
    "Webcomic": "Webcomics",
    "VideoGame": "Video Games",
    "TabletopGame": "Tabletop Games",
    "Music": "Music",
    "WebVideo": "Web Videos",
    "WebOriginal": "Web Original",
    "Website": "Websites",
    "Podcast": "Podcasts",
    "Radio": "Radio",
    "Theatre": "Theatre",
    "VisualNovel": "Visual Novels",
    "LightNovel": "Light Novels",
    "Franchise": "Franchise",
    "Ride": "Theme Parks",
    "ProWrestling": "Pro Wrestling",
    "Myth": "Mythology & Religion",
    "Roleplay": "Roleplay",
    "Fanfic": "Fan Works",
    "Creator": "Creator",
}


def media_for_namespace(namespace: str) -> str:
    """Best-effort human media label for a namespace; falls back to the slug."""
    return NAMESPACE_MEDIA.get(namespace, namespace)
