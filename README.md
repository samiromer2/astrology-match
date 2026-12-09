# ✨ Astrology Match: Sun, Moon & Rising ✨

> *"Is it fate, or is it just the Swiss Ephemeris?"* 🔭

A tiny desktop app that takes two people's birth details, works out their **Sun ☀️, Moon 🌙 and Rising ↑** signs, and gives a playful compatibility reading.

I built it quickly, with a little help from ChatGPT, after one question came up: *"wait, what's your Rising sign?"* Nobody knew, so a program had to settle it. 🤷‍♂️

![Astrology Match screenshot](docs/screenshot.png)

*Two fictional star-crossed users scored a cosmic 1/3. They're "a mixed combination," which is a nice way of saying they'll argue about the thermostat.* 🌡️

---

## 🪐 What it does

- **Finds the birthplace** with OpenStreetMap, so typing "Khartoum" or "Paris" just works 🗺️
- **Works out the local time zone**, including historical offsets, so your 12:00 really means *your* 12:00 ⏰
- **Calculates real planetary positions** with the [Swiss Ephemeris](https://www.astro.com/swisseph/), the same engine professional astrology software uses 🌌
- **Gives you three signs per person**, each with a short personality blurb
  - ☀️ **Sun:** who you are (supposedly)
  - 🌙 **Moon:** how you feel (supposedly)
  - ↑ **Rising:** how you come across (supposedly)
- **Scores the match** out of 3 with a deliberately simple rule 💞

## 🔥💧🌬️🌍 The "science" behind the score

Every sign belongs to one of four elements. For each placement (Sun, Moon, Rising), the pair earns **1 point** when:

| Pairing | Why it "works" |
|---|---|
| Same element | Two Fire signs: twice the drama, twice the fun 🔥🔥 |
| Fire + Air | Air feeds the fire 🔥🌬️ |
| Earth + Water | Water grows the garden 🌍💧 |

Any other pairing counts as a "contrast." Opposites attract, right? Or at least they argue in interesting ways. 😅

| Score | Reading |
|---|---|
| 3/3 | ⭐⭐⭐ Strong element harmony, so book the venue |
| 2/3 | ⭐⭐ Some harmony, with a few plot twists |
| 1/3 | ⭐ A mixed combination, so keep it interesting |
| 0/3 | 🌪️ Pure chaos, and possibly the best kind |

## 🚀 Run it

You need Python 3.10+ (Tkinter comes with Python) and an internet connection to look up the birthplace.

```bash
python3 -m pip install -r requirements.txt
python3 astrology_match_gui.py
```

Then enter, for each person:

- **Name**
- **Birth date** as `YYYY-MM-DD`
- **Birth time** as `HH:MM` (24-hour clock)
- **Birthplace** as `city, region, country`

> 💡 **Pro tip:** The Rising sign changes roughly every two hours, and it also depends on *where* you were born. Typing just a country name puts you in the middle of it, so use your actual city for the most accurate (and most cosmically judgmental) result. If you don't know your birth time, don't trust the Rising sign. The Moon sign may also be off.

## 🧰 Built with

- 🐍 Python + Tkinter
- 🌌 [`pyswisseph`](https://pypi.org/project/pyswisseph/) for planetary positions (tropical zodiac)
- 🗺️ [`geopy`](https://pypi.org/project/geopy/) with OpenStreetMap Nominatim for geocoding
- 🕰️ [`timezonefinder`](https://pypi.org/project/timezonefinder/) for coordinates to time zone

## ⚠️ Disclaimer

This app is **for entertainment and reflection only**. Astrology isn't scientifically validated, and a 1/3 score says nothing about whether two real people will get along. Please don't break up with anyone because of a Python script. 💔🐍

Made for fun. ✌️🌠
