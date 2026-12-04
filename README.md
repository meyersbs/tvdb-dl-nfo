# tvdb-dl-nfo

Pull TV series and episode metadata from TVDB (using your own API key) and write NFO files to disk.

**ABSOLUTELY NO AI WAS USED TO WRITE THIS TOOL**

## Installation

Clone the repository: `git clone git@github.com:meyersbs/tvdb-dl-nfo.git`

Install the dependencies in your favorite python environment: `pip install -r requirements.txt`

## Configuration

You need to set up a config file that contains your TVDB API key:

```
$ cat ~/.tvdb-dl-nfo/config
yOuR_tVdB_aPi_KeY
```

See [TVDB's API information](https://thetvdb.com/api-information) to get an API key.

## Usage

Command line takes six arguments:

- `TVDB_API_KEY_PATH`: Path to the config file containing your TVDB API key.
- `TVDB_ID`: The ID number of the show you want to match.
- `TVDB_ORDER`: The TVDB order you want to pull episode metadata for. One of:
  - default: the series' default order
  - official: aired order
  - dvd: DVD order
  - absolute: absolute order
  - alternate: alternate order
  - regional: regional order
  - altdvd: alternate DVD order
  - alttwo: alternate order two
- `TVDB_LANG`: The three character language code you want to pull metadata for, e.g. eng for English.
- `LOCAL_SHOW_PATH`: Path to the root directory of the TV series on disk.
- `OVERWRITE`: Boolean. 1 = Overwrite existing NFO files. 0 = Don't overwrite existing NFO files.

Example:
```
# English DVD order to show ID 77995 (CatDog), overwrite existing NFO files
$ python3 tvdb-dl-nfo.py ~/.tvdb-dl-nfo/config 77995 dvd eng /path/to/series/CatDog/ 1
```

## Limitations

- This code was written and tested on Linux. I have no idea if it will work on Windows/Mac.
- This code assumes your episodes names contain season/episode numbers in exactly this format: `S01E01`, `S02E10`, etc. It will not work with `1x01` formatted files.
- This code doesn't handle multi-episode files, e.g. `S01E01-E02`
- This code doesn't write all available metadata, just the basics, e.g. title, summary, air date, etc.
- This code doesn't handle movies.

## Contribution

I welcome pull requests for additional formats and metadata. Pull requests that contain AI written code will not be merged -- I don't have the time to verify AI slop.

## License

[MIT][LICENSE]

## References

- https://thetvdb.com/api-information
- https://github.com/thetvdb/tvdb-v4-python/tree/main
- 
