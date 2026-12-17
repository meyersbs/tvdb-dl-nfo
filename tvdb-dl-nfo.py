#!/usr/bin/env python3

#### PYTHON IMPORTS ################################################################################
import os
import re
import sys
from xml.sax.saxutils import escape


#### PACKAGE IMPORTS ###############################################################################
import tvdb_v4_official


#### GLOBALS #######################################################################################
TVDB_API_KEY_PATH = None
TVDB_ID = None
TVDB_ORDER = None
TVDB_LANG = None
LOCAL_SHOW_PATH = None
EPISODE_FILES = None

RE_EPISODE = re.compile(r"S\d\dE\d\d")
RE_EPISODE_2 = re.compile(r"S\d\dE\d\d-E\d\d")
RE_SEASON = re.compile(r"S\d+")
RE_NUMBER = re.compile(r"E\d+")
RE_NUMBER_2 = re.compile(r"E\d+-E\d+")

SHOW_NFO_STRING = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<tvshow>
    <title>{name}</title>
    <plot>{overview}</plot>
    <releasedate>{aired}</releasedate>
    <year>{year}</year>
</tvshow>
"""
EPISODE_NFO_XML ="""<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
"""
EPISODE_NFO_STRING ="""<episodedetails>
    <title>{name}</title>
    <season>{season}</season>
    <episode>{number}</episode>
    <plot>{overview}</plot>
    <aired>{aired}</aired>
</episodedetails>
"""


#### FUNCTIONS #####################################################################################
def getAPIKey(api_key_path):
    """
    Read TVDB API Key from disk. Expects a file with a single line containing your TVDB API Key.
    """
    api_key = None
    if os.path.exists(api_key_path):
        with open(api_key_path, "r") as f:
            lines = f.readlines()
            api_key = lines[0].rstrip()

        return api_key
    else:
        print("ERROR: Provided path '{}' does not exist!".format(api_key_path))
        exit


def createTVDBClient():
    """
    Set up connection to TVDB.
    """
    api_key = getAPIKey(TVDB_API_KEY_PATH)
    client = tvdb_v4_official.TVDB(api_key)
    
    return client


def getLocalFilePaths():
    """
    Parse the local files for the show for matching later.
    """
    episodes = list()
    if os.path.exists(LOCAL_SHOW_PATH):
        for root, dirs, files in os.walk(LOCAL_SHOW_PATH):
            for f in files:
                filepath = os.path.join(root, f)
                if os.path.exists(filepath):
                    # If the current file matches the pattern for filenames
                    if RE_EPISODE.search(filepath):
                         episodes.append(filepath)

        return episodes
    else:
        print("ERROR: Provided path '{}' does not exist!".format(LOCAL_SHOW_PATH))
        exit


def getOrderString(episode_file):
    """
    Grab the Season/Episode string from the episode filename, e.g. "S01E01" or "S01E01-E02"
    """
    # First, see if this is a multi-episode file
    result = RE_EPISODE_2.search(episode_file)
    if result:
        order_string = result.group()
    else:
        # If we get here, it's a single episode file
        result = RE_EPISODE.search(episode_file)
        order_string = result.group()

    return order_string


def getSeason(order_string):
    """
    Return the season number within the given order_string.
    """
    result = int(RE_SEASON.search(order_string).group()[1:])

    return result


def getNumbers(order_string):
    """
    Return a list of episode numbers within the fiven order_string.
    """
    numbers = list()
    result = RE_NUMBER_2.search(order_string)
    if result:
        start = int(result.group().split("-")[0][1:])
        end = int(result.group().split("-")[1][1:])
        for i in range(start, end+1):
            numbers.append(i)
    else:
        result = RE_NUMBER.search(order_string)
        numbers.append(int(result.group()[1:]))

    return numbers


def matchEpisodes(episode_dict):
    """
    For each episode file, create a dictionary mapping to the relevant episode metadata.
    """
    output_dict = dict()
    for episode_file in EPISODE_FILES:
        output_dict[episode_file] = list()
        order_string = getOrderString(episode_file)
        season = getSeason(order_string)
        numbers = getNumbers(order_string)

        for number in numbers:
            try:
                output_dict[episode_file].append(episode_dict[season][number])
            except:
                print("NOT FOUND ON TVBD: Season {}, Episode {}. Skipping...".format(
                    season, number)
                )
                output_dict.pop(episode_file)

    return output_dict


def formatText(text):
    """
    Escape special characters that break XML.
    """
    if text is None:
        return ""
    else:
        return escape(str(text))


def writeEpisodesNFO(episode_file, episodes_metadata):
    """
    Write the nfo file to disk alongside each episode file.
    """
    loc = os.path.splitext(episode_file)[0] + ".nfo"

    metadata = EPISODE_NFO_XML
    # For each episode contained in this file, concatenate the formated metadata
    for episode in episodes_metadata:
        episode_nfo_string = EPISODE_NFO_STRING.format(
            name = episode[2],
            season = episode[0],
            number = episode[1],
            overview = episode[3],
            aired = episode[4],
        )
        metadata = metadata + episode_nfo_string

    if os.path.exists(loc):
        if OVERWRITE:
            with open(loc, "w") as f:
                f.write(metadata)
                print("WROTE: {}".format(loc))
        else:
            print("DID NOT OVERWRITE: {}".format(loc))
    else:
        with open(loc, "w") as f:
            f.write(metadata)
            print("WROTE: {}".format(loc))


def writeSeriesNFO(name, overview, aired, year):
    """
    Write the tvshow.nfo file to disk.
    """
    loc = os.path.join(LOCAL_SHOW_PATH, "tvshow.nfo")
    series_nfo_string = SHOW_NFO_STRING.format(
        name = formatText(name),
        overview = formatText(overview),
        aired = aired,
        year = year,
    )

    if os.path.exists(loc):
        if OVERWRITE:
            with open(loc, "w") as f:
                f.write(series_nfo_string)
                print("WROTE: {}".format(loc))
        else:
            print("DID NOT OVERWRITE: {}".format(loc))
    else:
        with open(loc, "w") as f:
            f.write(series_nfo_string)
            print("WROTE: {}".format(loc))


def writeNfoFiles(client):
    """
    Write the tvshow.nfo and episode nfo files to disk.
    """
    series = client.get_series_extended(TVDB_ID)
    print("Found series '{}'...".format(series["name"]))

    writeSeriesNFO(
        series["name"],
        series["overview"],
        series["firstAired"],
        series["year"],
    )

    # Get a list of episodes from the TVDB API
    episodes = client.get_series_episodes(TVDB_ID, season_type=TVDB_ORDER, lang=TVDB_LANG)

    # For each episode, grab the metadata we care about and stuff it into a dictionary.
    episodes_dict = dict()
    for episode in episodes["episodes"]:
        season = episode["seasonNumber"]
        number = episode["number"]
        name = episode["name"]
        overview = episode["overview"]
        aired = episode["aired"]

        if season not in episodes_dict.keys():
            episodes_dict[season] = dict()
        episodes_dict[season][number] = [season, number, name, overview, aired]

    # Build a big dictionary with the episode filename as the keys. Each key points to a list of
    # episodes with their metadata.
    episode_files = matchEpisodes(episodes_dict)

    # For each episode file, write the nfo to disk.
    for key in sorted(episode_files.keys()):
        writeEpisodesNFO(key, episode_files[key])


#### MAIN ##########################################################################################
if __name__ == "__main__":
    args = sys.argv[1:]
    print(args)

    # Set up variables
    TVDB_API_KEY_PATH = args[0]
    TVDB_ID = args[1]
    TVDB_ORDER = args[2]
    TVDB_LANG = args[3]
    LOCAL_SHOW_PATH = args[4]
    OVERWRITE = bool(int(args[5]))

    # Parse Local Files
    EPISODE_FILES = getLocalFilePaths()

    # Create Client
    tvdb_client = createTVDBClient()

    # Write NFO Files to Disk
    writeNfoFiles(tvdb_client)
