from datetime import datetime, timedelta, timezone
from pathlib import Path
from xml.sax.saxutils import escape

TZ = timezone(timedelta(hours=8))
CHANNEL_ID = "OneSportsHD.ph"
CHANNEL_NAME = "One Sports HD"
DAYS_AHEAD = 3


def fmt(dt: datetime) -> str:
    return dt.strftime("%Y%m%d%H%M%S +0800")


def slots_for_day(day: datetime):
    wd = day.weekday()
    if wd < 5:
        friday_primetime = (
            "Primetime LIVE Games (PBA / PVL / UAAP / ONE Friday Fights)"
            if wd == 4
            else "Primetime LIVE Games (PBA / PVL / UAAP)"
        )
        return [
            (5, 0, 8, 0, "Replays (UAAP / PVL) / Starting Lineup"),
            (8, 0, 12, 30, "LIVE NBA Games / Playoffs / College Replays"),
            (12, 30, 15, 30, "Delayed International Leagues (Japan B.League / EuroLeague)"),
            (15, 30, 18, 30, "The Bounce / PVL / UAAP Replays"),
            (18, 30, 19, 0, "Starting Lineup"),
            (19, 0, 22, 0, friday_primetime),
            (22, 0, 29, 0, "Late Night Replays"),
        ]
    sunday_morning = (
        "Family TV Mass / Sabong TV / Agri TV / Bakbakan Na!"
        if wd == 6
        else "Sabong TV / Agri TV / Bakbakan Na!"
    )
    return [
        (5, 0, 6, 0, "Morning Replays"),
        (6, 0, 10, 0, sunday_morning),
        (10, 0, 15, 30, "College Sports / ONE Weekly / Tournament Replays"),
        (15, 30, 22, 0, "LIVE Double-Headers (PVL / UAAP / PBA)"),
        (22, 0, 29, 0, "Late Night Replays"),
    ]


def main():
    now_ph = datetime.now(TZ).replace(hour=0, minute=0, second=0, microsecond=0)
    lines = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<tv generator-info-name="OneSportsAutoEPG">',
        f'  <channel id="{escape(CHANNEL_ID)}">',
        f'    <display-name lang="en">{escape(CHANNEL_NAME)}</display-name>',
        "  </channel>",
    ]

    for offset in range(-1, DAYS_AHEAD + 1):
        day = now_ph + timedelta(days=offset)
        for sh, sm, eh, em, title in slots_for_day(day):
            start = day + timedelta(hours=sh, minutes=sm)
            stop = day + timedelta(hours=eh, minutes=em)
            lines.append(
                f'  <programme start="{fmt(start)}" stop="{fmt(stop)}" channel="{escape(CHANNEL_ID)}">'
            )
            lines.append(f'    <title lang="en">{escape(title)}</title>')
            lines.append("  </programme>")

    lines.append("</tv>")
    out = Path("epg.xml")
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
