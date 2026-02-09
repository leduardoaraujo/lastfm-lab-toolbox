# infer mood from tags

import csv
import time
import os
import re
import argparse
from collections import Counter
from dotenv import load_dotenv
from .api import LastFM

load_dotenv()

API_KEY = os.getenv("API_KEY")
REQUEST_DELAY = 0.2
MOODS = {"party", "energetic", "calm", "chill", "melancholic", "sad", "angry", "dark", "weird", "romantic", "nostalgic", "sophisticated", "indie", "unknown"}

MOOD_RULES = {
    "phrase": [
        ("sad core", "sad", 5),
        ("depressive", "sad", 5),
        ("heartbreak", "sad", 4),
        ("melancholic", "melancholic", 5),
        ("melancholy", "melancholic", 5),
        ("slowcore", "melancholic", 4),
        ("midwest emo", "melancholic", 4),
        ("emo", "melancholic", 3),
        ("dark ambient", "dark", 5),
        ("goth", "dark", 4),
        ("post-punk", "dark", 3),
        ("industrial", "dark", 3),
        ("club", "party", 3),
        ("dance-pop", "party", 3),
        ("hyperpop", "party", 3),
        ("edm", "party", 4),
        ("house", "party", 4),
        ("techno", "party", 4),
        ("trance", "party", 4),
        ("avant-garde", "weird", 5),
        ("experimental", "weird", 4),
        ("noise", "weird", 4),
        ("glitch", "weird", 3),
        ("jazz", "sophisticated", 3),
        ("bossa nova", "sophisticated", 4),
        ("mpb", "sophisticated", 3),
        ("ambient", "chill", 4),
        ("downtempo", "chill", 4),
        ("lo-fi", "chill", 3),
        ("dream pop", "chill", 3),
        ("shoegaze", "chill", 2),
        ("acoustic", "calm", 3),
        ("singer-songwriter", "calm", 3),
        ("folk", "calm", 3),
        ("conscious hip hop", "sophisticated", 2),
        ("jazz rap", "sophisticated", 3),
        ("trap", "energetic", 3),
        ("hardcore hip hop", "energetic", 4),
        ("romantic", "romantic", 4),
        ("love", "romantic", 2),
        ("nostalgic", "nostalgic", 4),
    ],
    "token": [
        ("metal", "angry", 3),
        ("hardcore", "angry", 3),
        ("screamo", "angry", 4),
        ("grindcore", "angry", 5),
        ("punk", "energetic", 3),
        ("rock", "energetic", 1),
        ("rap", "energetic", 2),
        ("hip-hop", "energetic", 2),
        ("hip", "energetic", 0),
        ("pop", "happy", 1),
        ("happy", "happy", 5),
        ("uplifting", "happy", 4),
        ("chill", "chill", 4),
        ("mellow", "calm", 3),
        ("soft", "calm", 2),
        ("indie", "indie", 2),
        ("alternative", "indie", 1),
    ]
}

ANTI_RULES = [("ambient", "energetic", 2), ("ambient", "party", 3), ("downtempo", "energetic", 2), ("acoustic", "party", 2), ("sad", "happy", 4), ("melancholy", "happy", 4), ("depressive", "party", 4)]

def normalize_tag(t: str) -> str:
    return re.sub(r"\s+", " ", t.strip().lower())


def tokenize(tag: str):
    return re.findall(r"[a-z0-9]+", tag.lower())

def map_tags_to_mood(tags):
    scores = Counter()

    norm_tags = [normalize_tag(t) for t in tags if t]
    token_sets = [set(tokenize(t)) for t in norm_tags]
    
    for phrase, mood, w in MOOD_RULES["phrase"]:
        for t in norm_tags:
            if phrase.lower() in t:
                scores[mood] += w
    
    for token, mood, w in MOOD_RULES["token"]:
        if w > 0:
            for ts in token_sets:
                if token.lower() in ts:
                    scores[mood] += w
    
    for trigger, mood, w in ANTI_RULES:
        for t in norm_tags:
            if trigger.lower() in t:
                scores[mood] -= w

    if not scores:
        return "unknown"

    priority = ["sad", "melancholic", "dark", "angry", "weird", "sophisticated", "romantic", "nostalgic", "chill", "calm", "party", "energetic", "happy", "indie"]
    best_score = max(scores.values())
    tied = [m for m, s in scores.items() if s == best_score]
    for p in priority:
        if p in tied:
            return p
    return tied[0]

def gather_tags(api: LastFM, artist: str, track: str = None):
    tags = []
    try:
        for t in api.artist.get_top_tags(artist):
            tags.append(t.get('name', '') if isinstance(t, dict) else t)
    except Exception:
        pass

    if track:
        try:
            for t in api.track.get_top_tags(artist, track):
                tags.append(t.get('name', '') if isinstance(t, dict) else t)
        except Exception:
            pass

    seen = set()
    result = []
    for t in tags:
        nt = normalize_tag(t)
        if nt and nt not in seen:
            seen.add(nt)
            result.append(nt)
    return result

def read_csv_tracks(filename, max_rows=None):
    tracks = []
    with open(filename, 'r', encoding='utf-8') as f:
        for i, row in enumerate(csv.reader(f)):
            if max_rows and i >= max_rows:
                break
            if not row or len(row) < 2:
                continue
            artist = row[0].strip('"')
            track = row[1].strip('"')
            album = row[2].strip('"') if len(row) > 2 else ''
            tracks.append((artist, track, album, row))
    return tracks


def write_output(input_filename, rows_with_mood):
    outname = f"{input_filename}.moods.csv"
    with open(outname, 'w', encoding='utf-8', newline='') as f:
        writer = csv.writer(f)
        for original_row, mood in rows_with_mood:
            writer.writerow(original_row + [mood])
    return outname

def main():
    parser = argparse.ArgumentParser()
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument('--csv', '-c', help='input CSV file')
    group.add_argument('--user', '-u', help='lastfm username')
    parser.add_argument('--limit', type=int, default=250, help='max tracks/artists')
    args = parser.parse_args()

    api = LastFM(API_KEY, None)

    if args.csv:
        tracks = read_csv_tracks(args.csv, max_rows=args.limit)
        print(f'{len(tracks)} tracks from {args.csv}')

        rows_with_mood = []
        for i, (artist, track, album, original_row) in enumerate(tracks, 1):
            tags = gather_tags(api, artist, track)
            mood = map_tags_to_mood(tags)
            print(f'[{i}/{len(tracks)}] {artist} - {track} -> {mood}')
            rows_with_mood.append((original_row, mood))
            time.sleep(REQUEST_DELAY)

        outname = write_output(args.csv, rows_with_mood)
        print(f'output: {outname}')

    elif args.user:
        print(f'fetching {args.limit} artists for {args.user}')
        try:
            top = api.user.get_top_artists(args.user, limit=args.limit)
        except Exception as e:
            print(f'error: {e}')
            return

        out_rows = []
        for i, a in enumerate(top, 1):
            artist_name = a.get('name') if isinstance(a, dict) else str(a)
            playcount = int(a.get('playcount', 0)) if isinstance(a, dict) else 0
            
            tags = []
            try:
                for tag in api.artist.get_top_tags(artist_name):
                    tags.append(tag.get('name', '') if isinstance(tag, dict) else tag)
            except Exception:
                pass
            
            mood = map_tags_to_mood(tags)
            print(f'[{i}/{len(top)}] {artist_name} -> {mood}')
            out_rows.append([artist_name, playcount, mood, ", ".join(tags[:10])])
            time.sleep(REQUEST_DELAY)

        outname = f'user_{args.user}_top{len(top)}_moods.csv'
        with open(outname, 'w', encoding='utf-8', newline='') as f:
            writer = csv.writer(f)
            writer.writerow(['artist', 'playcount', 'mood', 'top_tags'])
            writer.writerows(out_rows)
        print(f'output: {outname}')


if __name__ == '__main__':
    main()
