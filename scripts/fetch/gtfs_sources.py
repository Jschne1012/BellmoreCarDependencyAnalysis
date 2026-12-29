"""Current download addresses for the two GTFS feeds used in this study.
NICE moved its feed when nicebus.com was rebuilt in December 2026: the old address
(nicebus.com/NICE/media/nicebus-gtfs/NICE_GTFS.zip) now returns 404, and the file sits on the
site's open-data page under an address that changes with each upload. nice_url() reads that page
for the current link and falls back to the MobilityData mirror (feed mdb-521).
Run directly to print both addresses:  python3 scripts/fetch/gtfs_sources.py"""
import re, urllib.request

LIRR_URL = 'https://rrgtfsfeeds.s3.amazonaws.com/gtfslirr.zip'
NICE_OPENDATA = 'https://www.nicebus.com/opendata'
NICE_FALLBACK = 'https://files.mobilitydatabase.org/mdb-521/latest.zip'


def nice_url():
    try:
        html = urllib.request.urlopen(NICE_OPENDATA, timeout=60).read().decode('utf-8', 'replace')
        m = re.search(r'https://www\.nicebus\.com/_files/archives/[0-9a-f_]+\.zip\?dn=NICE_GTFS\.zip', html)
        if m:
            return m.group(0)
    except Exception:
        pass
    return NICE_FALLBACK


if __name__ == '__main__':
    print('LIRR', LIRR_URL)
    print('NICE', nice_url())
