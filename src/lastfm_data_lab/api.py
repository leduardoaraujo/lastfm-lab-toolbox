import hashlib
import time
import webbrowser
from datetime import datetime
from typing import Optional, List, Dict, Any
import requests


class LastFMError(Exception):
    def __init__(self, code: int, message: str):
        self.code = code
        self.message = message
        super().__init__(f"[{code}] {message}")


class LastFMBase:
    API_URL = "https://ws.audioscrobbler.com/2.0/"

    def __init__(self, client: "LastFM"):
        self._client = client

    def _call(self, method: str, params: dict = None, http_method: str = "GET") -> dict:
        return self._client._api_call(method, params or {}, http_method)


class Album(LastFMBase):
    def get_info(self, artist: str, album: str, username: str = None) -> dict:
        params = {"artist": artist, "album": album}
        if username:
            params["username"] = username
        return self._call("album.getInfo", params)

    def get_tags(self, artist: str, album: str, user: str = None) -> list:
        params = {"artist": artist, "album": album}
        if user:
            params["user"] = user
        result = self._call("album.getTags", params)
        return result.get("tags", {}).get("tag", [])

    def get_top_tags(self, artist: str, album: str) -> list:
        result = self._call("album.getTopTags", {"artist": artist, "album": album})
        return result.get("toptags", {}).get("tag", [])

    def search(self, album: str, limit: int = 30, page: int = 1) -> dict:
        return self._call("album.search", {"album": album, "limit": limit, "page": page})


class Artist(LastFMBase):
    def get_info(self, artist: str, username: str = None) -> dict:
        params = {"artist": artist}
        if username:
            params["username"] = username
        return self._call("artist.getInfo", params)

    def get_similar(self, artist: str, limit: int = 30) -> list:
        result = self._call("artist.getSimilar", {"artist": artist, "limit": limit})
        return result.get("similarartists", {}).get("artist", [])

    def get_tags(self, artist: str, user: str = None) -> list:
        params = {"artist": artist}
        if user:
            params["user"] = user
        result = self._call("artist.getTags", params)
        return result.get("tags", {}).get("tag", [])

    def get_top_tags(self, artist: str) -> list:
        result = self._call("artist.getTopTags", {"artist": artist})
        return result.get("toptags", {}).get("tag", [])

    def get_top_albums(self, artist: str, limit: int = 50, page: int = 1) -> list:
        result = self._call("artist.getTopAlbums", {"artist": artist, "limit": limit, "page": page})
        return result.get("topalbums", {}).get("album", [])

    def get_top_tracks(self, artist: str, limit: int = 50, page: int = 1) -> list:
        result = self._call("artist.getTopTracks", {"artist": artist, "limit": limit, "page": page})
        return result.get("toptracks", {}).get("track", [])

    def search(self, artist: str, limit: int = 30, page: int = 1) -> dict:
        return self._call("artist.search", {"artist": artist, "limit": limit, "page": page})


class Chart(LastFMBase):
    def get_top_artists(self, limit: int = 50, page: int = 1) -> list:
        result = self._call("chart.getTopArtists", {"limit": limit, "page": page})
        return result.get("artists", {}).get("artist", [])

    def get_top_tags(self, limit: int = 50, page: int = 1) -> list:
        result = self._call("chart.getTopTags", {"limit": limit, "page": page})
        return result.get("tags", {}).get("tag", [])

    def get_top_tracks(self, limit: int = 50, page: int = 1) -> list:
        result = self._call("chart.getTopTracks", {"limit": limit, "page": page})
        return result.get("tracks", {}).get("track", [])


class Geo(LastFMBase):
    def get_top_artists(self, country: str, limit: int = 50, page: int = 1) -> list:
        result = self._call("geo.getTopArtists", {"country": country, "limit": limit, "page": page})
        return result.get("topartists", {}).get("artist", [])

    def get_top_tracks(self, country: str, limit: int = 50, page: int = 1) -> list:
        result = self._call("geo.getTopTracks", {"country": country, "limit": limit, "page": page})
        return result.get("tracks", {}).get("track", [])


class Library(LastFMBase):
    def get_artists(self, user: str, limit: int = 50, page: int = 1) -> list:
        result = self._call("library.getArtists", {"user": user, "limit": limit, "page": page})
        return result.get("artists", {}).get("artist", [])


class Tag(LastFMBase):
    def get_info(self, tag: str) -> dict:
        return self._call("tag.getInfo", {"tag": tag})

    def get_similar(self, tag: str) -> list:
        result = self._call("tag.getSimilar", {"tag": tag})
        return result.get("similartags", {}).get("tag", [])

    def get_top_albums(self, tag: str, limit: int = 50, page: int = 1) -> list:
        result = self._call("tag.getTopAlbums", {"tag": tag, "limit": limit, "page": page})
        return result.get("albums", {}).get("album", [])

    def get_top_artists(self, tag: str, limit: int = 50, page: int = 1) -> list:
        result = self._call("tag.getTopArtists", {"tag": tag, "limit": limit, "page": page})
        return result.get("topartists", {}).get("artist", [])

    def get_top_tags(self) -> list:
        result = self._call("tag.getTopTags")
        return result.get("toptags", {}).get("tag", [])

    def get_top_tracks(self, tag: str, limit: int = 50, page: int = 1) -> list:
        result = self._call("tag.getTopTracks", {"tag": tag, "limit": limit, "page": page})
        return result.get("tracks", {}).get("track", [])


class Track(LastFMBase):
    def get_info(self, artist: str, track: str, username: str = None) -> dict:
        params = {"artist": artist, "track": track}
        if username:
            params["username"] = username
        return self._call("track.getInfo", params)

    def get_similar(self, artist: str, track: str, limit: int = 30) -> list:
        result = self._call("track.getSimilar", {"artist": artist, "track": track, "limit": limit})
        return result.get("similartracks", {}).get("track", [])

    def get_tags(self, artist: str, track: str, user: str = None) -> list:
        params = {"artist": artist, "track": track}
        if user:
            params["user"] = user
        result = self._call("track.getTags", params)
        return result.get("tags", {}).get("tag", [])

    def get_top_tags(self, artist: str, track: str) -> list:
        result = self._call("track.getTopTags", {"artist": artist, "track": track})
        return result.get("toptags", {}).get("tag", [])

    def search(self, track: str, artist: str = None, limit: int = 30, page: int = 1) -> dict:
        params = {"track": track, "limit": limit, "page": page}
        if artist:
            params["artist"] = artist
        return self._call("track.search", params)

    def love(self, artist: str, track: str) -> dict:
        return self._call("track.love", {"artist": artist, "track": track}, http_method="POST")

    def unlove(self, artist: str, track: str) -> dict:
        return self._call("track.unlove", {"artist": artist, "track": track}, http_method="POST")

    def update_now_playing(self, artist: str, track: str, album: str = None, duration: int = None) -> dict:
        params = {"artist": artist, "track": track}
        if album:
            params["album"] = album
        if duration:
            params["duration"] = str(duration)
        return self._call("track.updateNowPlaying", params, http_method="POST")

    def scrobble(self, artist: str, track: str, timestamp: int = None,
                 album: str = None, duration: int = None) -> dict:
        timestamp = timestamp or int(time.time())
        params = {"artist": artist, "track": track, "timestamp": str(timestamp)}
        if album:
            params["album"] = album
        if duration:
            params["duration"] = str(duration)
        return self._call("track.scrobble", params, http_method="POST")

    def scrobble_batch(self, tracks: List[dict]) -> dict:
        if len(tracks) > 50:
            raise ValueError("max 50 scrobbles per batch")
        
        params = {}
        for i, t in enumerate(tracks):
            params[f"artist[{i}]"] = t["artist"]
            params[f"track[{i}]"] = t["track"]
            params[f"timestamp[{i}]"] = str(t.get("timestamp", int(time.time())))
            if t.get("album"):
                params[f"album[{i}]"] = t["album"]
            if t.get("duration"):
                params[f"duration[{i}]"] = str(t["duration"])
        return self._call("track.scrobble", params, http_method="POST")


class User(LastFMBase):
    def get_info(self, user: str) -> dict:
        result = self._call("user.getInfo", {"user": user})
        return result.get("user", {})

    def get_friends(self, user: str, limit: int = 50, page: int = 1) -> list:
        result = self._call("user.getFriends", {"user": user, "limit": limit, "page": page})
        return result.get("friends", {}).get("user", [])

    def get_loved_tracks(self, user: str, limit: int = 50, page: int = 1) -> list:
        result = self._call("user.getLovedTracks", {"user": user, "limit": limit, "page": page})
        return result.get("lovedtracks", {}).get("track", [])

    def get_recent_tracks(self, user: str, limit: int = 50, page: int = 1, from_ts: int = None, to_ts: int = None) -> list:
        params = {"user": user, "limit": limit, "page": page}
        if from_ts:
            params["from"] = from_ts
        if to_ts:
            params["to"] = to_ts
        result = self._call("user.getRecentTracks", params)
        return result.get("recenttracks", {}).get("track", [])

    def get_top_albums(self, user: str, period: str = "overall", limit: int = 50, page: int = 1) -> list:
        result = self._call("user.getTopAlbums", {"user": user, "period": period, "limit": limit, "page": page})
        return result.get("topalbums", {}).get("album", [])

    def get_top_artists(self, user: str, period: str = "overall", limit: int = 50, page: int = 1) -> list:
        result = self._call("user.getTopArtists", {"user": user, "period": period, "limit": limit, "page": page})
        return result.get("topartists", {}).get("artist", [])

    def get_top_tags(self, user: str, limit: int = 50) -> list:
        return self._call("user.getTopTags", {"user": user, "limit": limit}).get("toptags", {}).get("tag", [])

    def get_top_tracks(self, user: str, period: str = "overall", limit: int = 50, page: int = 1) -> list:
        result = self._call("user.getTopTracks", {"user": user, "period": period, "limit": limit, "page": page})
        return result.get("toptracks", {}).get("track", [])

    def get_weekly_album_chart(self, user: str, from_ts: int = None, to_ts: int = None) -> list:
        params = {"user": user}
        if from_ts:
            params["from"] = from_ts
        if to_ts:
            params["to"] = to_ts
        result = self._call("user.getWeeklyAlbumChart", params)
        return result.get("weeklyalbumchart", {}).get("album", [])

    def get_weekly_artist_chart(self, user: str, from_ts: int = None, to_ts: int = None) -> list:
        params = {"user": user}
        if from_ts:
            params["from"] = from_ts
        if to_ts:
            params["to"] = to_ts
        result = self._call("user.getWeeklyArtistChart", params)
        return result.get("weeklyartistchart", {}).get("artist", [])

    def get_weekly_chart_list(self, user: str) -> list:
        result = self._call("user.getWeeklyChartList", {"user": user})
        return result.get("weeklychartlist", {}).get("chart", [])

    def get_weekly_track_chart(self, user: str, from_ts: int = None, to_ts: int = None) -> list:
        params = {"user": user}
        if from_ts:
            params["from"] = from_ts
        if to_ts:
            params["to"] = to_ts
        result = self._call("user.getWeeklyTrackChart", params)
        return result.get("weeklytrackchart", {}).get("track", [])


class LastFM:

    API_URL = "https://ws.audioscrobbler.com/2.0/"

    def __init__(self, api_key: str, api_secret: str = None):
        self.api_key = api_key
        self.api_secret = api_secret
        self.session_key: Optional[str] = None
        self.username: Optional[str] = None

        # Inicializa os grupos de endpoints
        self.album = Album(self)
        self.artist = Artist(self)
        self.chart = Chart(self)
        self.geo = Geo(self)
        self.library = Library(self)
        self.tag = Tag(self)
        self.track = Track(self)
        self.user = User(self)

    def _get_signature(self, params: dict) -> str:
        if not self.api_secret:
            raise ValueError("api_secret required")
        param_string = "".join([f"{k}{v}" for k, v in sorted(params.items())])
        return hashlib.md5(f"{param_string}{self.api_secret}".encode('utf-8')).hexdigest()

    def _api_call(self, method: str, params: dict, http_method: str = "GET") -> dict:
        params.update({"method": method, "api_key": self.api_key, "format": "json"})

        if http_method == "POST":
            if self.session_key:
                params["sk"] = self.session_key
            params["api_sig"] = self._get_signature({k: v for k, v in params.items() if k != "format"})

        response = requests.post(self.API_URL, data=params) if http_method == "POST" else requests.get(self.API_URL, params=params)
        result = response.json()

        if "error" in result:
            raise LastFMError(result["error"], result.get("message", "unknown error"))
        return result

    def authenticate(self, session_key: str = None) -> str:
        if session_key:
            self.session_key = session_key
            return session_key

        token = self._api_call("auth.getToken", {})["token"]
        auth_url = f"https://www.last.fm/api/auth/?api_key={self.api_key}&token={token}"
        
        print(f"auth url: {auth_url}")
        webbrowser.open(auth_url)
        input("enter after auth...")

        params = {
            "token": token,
            "api_key": self.api_key,
            "method": "auth.getSession",
            "format": "json",
            "api_sig": self._get_signature({"method": "auth.getSession", "token": token, "api_key": self.api_key})
        }

        result = requests.get(self.API_URL, params=params).json()
        if "session" not in result:
            raise LastFMError(0, f"auth error: {result}")
        
        self.session_key = result["session"]["key"]
        self.username = result["session"]["name"]
        print(f"auth ok: {self.username}")
        return self.session_key

    def is_authenticated(self) -> bool:
        return self.session_key is not None
