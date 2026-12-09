#!/usr/bin/env python3
"""
Small two-person astrology chart + playful compatibility GUI.

Requires:
    python -m pip install -r requirements.txt

The app uses Swiss Ephemeris for tropical Sun/Moon/Ascendant calculations.
Birthplace lookup uses OpenStreetMap Nominatim and timezonefinder.
Astrology compatibility is an entertainment-only interpretation, not science.
"""
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime, timezone
from zoneinfo import ZoneInfo
from geopy.geocoders import Nominatim
from timezonefinder import TimezoneFinder
import swisseph as swe

SIGNS = [
    ("Aries", "♈", "Fire", "bold, energetic, competitive and impulsive"),
    ("Taurus", "♉", "Earth", "patient, loyal, practical and stubborn"),
    ("Gemini", "♊", "Air", "curious, talkative, adaptable and sociable"),
    ("Cancer", "♋", "Water", "caring, emotional, protective and intuitive"),
    ("Leo", "♌", "Fire", "confident, expressive, generous and dramatic"),
    ("Virgo", "♍", "Earth", "analytical, organized, practical and detail-oriented"),
    ("Libra", "♎", "Air", "diplomatic, charming, balanced and sometimes indecisive"),
    ("Scorpio", "♏", "Water", "intense, private, passionate and determined"),
    ("Sagittarius", "♐", "Fire", "adventurous, independent, optimistic and freedom-loving"),
    ("Capricorn", "♑", "Earth", "ambitious, disciplined, responsible and serious"),
    ("Aquarius", "♒", "Air", "independent, unconventional, intellectual and innovative"),
    ("Pisces", "♓", "Water", "imaginative, compassionate, sensitive and dreamy"),
]
ELEMENTS = {s[0]: s[2] for s in SIGNS}
SIGN_INDEX = {s[0]: i for i, s in enumerate(SIGNS)}
PLANETS = {"Sun": swe.SUN, "Moon": swe.MOON}
GEOCODER = Nominatim(user_agent="small_astrology_match_gui/1.0")
TZ_FINDER = TimezoneFinder()

def sign_for_longitude(longitude):
    return SIGNS[int((longitude % 360) // 30)][0]

def get_birth_chart(name, date_text, time_text, place_text):
    try:
        local_dt = datetime.strptime(date_text.strip() + " " + time_text.strip(), "%Y-%m-%d %H:%M")
    except ValueError:
        raise ValueError("Use date YYYY-MM-DD and time HH:MM (24-hour clock).")

    if not place_text.strip():
        raise ValueError("Enter a birthplace (city, region, country).")

    try:
        location = GEOCODER.geocode(place_text.strip(), exactly_one=True, timeout=12)
    except Exception as exc:
        raise RuntimeError(f"Could not look up the birthplace. Check your internet connection.\n{exc}")
    if not location:
        raise ValueError(f"Could not find “{place_text}”. Try adding the country.")

    tz_name = TZ_FINDER.timezone_at(lat=location.latitude, lng=location.longitude)
    if not tz_name:
        raise ValueError("Could not determine the time zone for that birthplace.")
    local_dt = local_dt.replace(tzinfo=ZoneInfo(tz_name))
    utc_dt = local_dt.astimezone(timezone.utc)
    hour = utc_dt.hour + utc_dt.minute / 60 + utc_dt.second / 3600
    jd_ut = swe.julday(utc_dt.year, utc_dt.month, utc_dt.day, hour, swe.GREG_CAL)

    sun_lon = swe.calc_ut(jd_ut, swe.SUN, swe.FLG_SWIEPH)[0][0]
    moon_lon = swe.calc_ut(jd_ut, swe.MOON, swe.FLG_SWIEPH)[0][0]
    # Placidus houses; ascmc[0] is the Ascendant.
    _, ascmc = swe.houses_ex(jd_ut, location.latitude, location.longitude, b'P')
    asc_lon = ascmc[0]

    return {
        "name": name.strip() or "Person",
        "Sun": sign_for_longitude(sun_lon),
        "Moon": sign_for_longitude(moon_lon),
        "Rising": sign_for_longitude(asc_lon),
        "place": location.address,
        "timezone": tz_name,
    }

def pair_score(a, b):
    # Simple, transparent rule: same element = 1 point; complementary
    # traditional pairs (Fire/Air, Earth/Water) = 1 point; otherwise 0.
    # This is a playful summary, not a validated compatibility measure.
    score = 0
    details = []
    for placement in ("Sun", "Moon", "Rising"):
        sa, sb = a[placement], b[placement]
        ea, eb = ELEMENTS[sa], ELEMENTS[sb]
        good = (ea == eb) or ({ea, eb} in ({"Fire", "Air"}, {"Earth", "Water"}))
        if good:
            score += 1
            verdict = "element pairing traditionally considered harmonious"
        else:
            verdict = "different elements; astrologers might describe this as a contrast"
        details.append((placement, sa, sb, verdict))
    return score, details

class PersonPanel(ttk.LabelFrame):
    def __init__(self, master, title):
        super().__init__(master, text=title, padding=10)
        self.vars = {
            "name": tk.StringVar(),
            "date": tk.StringVar(),
            "time": tk.StringVar(value="12:00"),
            "place": tk.StringVar(),
        }
        fields = [
            ("Name", "name", "e.g. Alex"),
            ("Birth date", "date", "YYYY-MM-DD"),
            ("Birth time", "time", "HH:MM, 24-hour"),
            ("Birthplace", "place", "City, region, country"),
        ]
        for r, (label, key, hint) in enumerate(fields):
            ttk.Label(self, text=label).grid(row=r, column=0, sticky="w", padx=(0, 8), pady=4)
            entry = ttk.Entry(self, textvariable=self.vars[key], width=29)
            entry.grid(row=r, column=1, sticky="ew", pady=4)
            if key in ("date", "place"):
                entry.insert(0, "")
        self.columnconfigure(1, weight=1)

    def values(self):
        return [self.vars[k].get() for k in ("name", "date", "time", "place")]

class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Astrology Match — Sun, Moon & Rising")
        self.geometry("760x650")
        self.minsize(680, 590)
        self.configure(padx=14, pady=12)
        ttk.Label(self, text="Two-Person Astrology Match", font=("TkDefaultFont", 16, "bold")).pack(anchor="w")
        ttk.Label(self, text="Enter each person's birth details. Birthplace is used to calculate local time zone and Rising sign.",
                  wraplength=710).pack(anchor="w", pady=(3, 10))

        panels = ttk.Frame(self)
        panels.pack(fill="x")
        self.p1 = PersonPanel(panels, "Person 1")
        self.p2 = PersonPanel(panels, "Person 2")
        self.p1.grid(row=0, column=0, sticky="nsew", padx=(0, 6))
        self.p2.grid(row=0, column=1, sticky="nsew", padx=(6, 0))
        panels.columnconfigure(0, weight=1)
        panels.columnconfigure(1, weight=1)

        ttk.Button(self, text="Calculate signs & compare", command=self.calculate).pack(anchor="w", pady=10)
        self.output = tk.Text(self, height=18, wrap="word", font=("TkDefaultFont", 10), padx=8, pady=8)
        self.output.pack(fill="both", expand=True)
        self.output.insert("1.0", "Results will appear here.\n\nTip: if the birth time is unknown, the Moon and especially Rising sign may be inaccurate. The app needs an internet connection to look up the birthplace.")
        self.output.configure(state="disabled")
        ttk.Label(self, text="For entertainment and reflection only — astrology is not scientifically validated. "
                             "Birth time and location accuracy matter.", foreground="#555").pack(anchor="w", pady=(8, 0))

    def calculate(self):
        try:
            vals1 = self.p1.values()
            vals2 = self.p2.values()
            charts = [
                get_birth_chart(vals1[0], vals1[1], vals1[2], vals1[3]),
                get_birth_chart(vals2[0], vals2[1], vals2[2], vals2[3]),
            ]
        except Exception as exc:
            messagebox.showerror("Could not calculate", str(exc))
            return

        a, b = charts
        score, details = pair_score(a, b)
        lines = []
        for chart in charts:
            lines.append(f"{chart['name']} — birth chart")
            lines.append(f"  ☀ Sun:    {chart['Sun']} — {SIGNS[SIGN_INDEX[chart['Sun']]][3]}.")
            lines.append(f"  ☾ Moon:   {chart['Moon']} — {SIGNS[SIGN_INDEX[chart['Moon']]][3]}.")
            lines.append(f"  ↑ Rising: {chart['Rising']} — {SIGNS[SIGN_INDEX[chart['Rising']]][3]}.")
            lines.append(f"  Birthplace: {chart['place']}")
            lines.append(f"  Time zone used: {chart['timezone']}")
            lines.append("")
        lines.append("COMPATIBILITY SNAPSHOT")
        lines.append(f"Simple element-based score: {score}/3")
        labels = {3: "Astrology-style reading: strong element harmony",
                  2: "Astrology-style reading: some harmony, with a few contrasts",
                  1: "Astrology-style reading: a mixed combination",
                  0: "Astrology-style reading: more contrasting elements"}
        lines.append(labels[score])
        lines.append("")
        for placement, sa, sb, verdict in details:
            lines.append(f"{placement}: {sa} + {sb} — {verdict}.")
        lines.append("")
        lines.append("This score only compares the three element pairings using a deliberately simple rule. "
                     "It does not measure whether two real people will get along.")
        self.output.configure(state="normal")
        self.output.delete("1.0", "end")
        self.output.insert("1.0", "\n".join(lines))
        self.output.configure(state="disabled")

if __name__ == "__main__":
    App().mainloop()
