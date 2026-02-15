#!/usr/bin/env python3
import curses
import time
import datetime as dt
import signal
import os
from dataclasses import dataclass
from typing import Optional, List, Tuple

import requests

# -----------------------------
# Config (edit these)
# -----------------------------
LATITUDE = 40.7934
LONGITUDE = -77.8600
TIMEZONE = "America/New_York"

UNITS = "F"  # "F" or "C"
MONDAY_FIRST = True

WEATHER_REFRESH_SECONDS = 600  # 10 minutes
CLOCK_TICK_SECONDS = 1

USE_ASCII_BORDERS = False  # Set to True if terminal doesn't support Unicode

# -----------------------------
# Font definitions - each optimized for different panel shapes
# -----------------------------

# CLOCK FONT: 7x5 digital style - balanced proportions
DIGIT_CLOCK = {
    "0": ["██████", 
          "█    █", 
          "█    █", 
          "█    █", 
          "█    █", 
          "██████"],

    "1": ["  ██  ", 
          "████  ", 
          "  ██  ", 
          "  ██  ", 
          "  ██  ", 
          "██████"],

    "2": ["██████", 
          "     █", 
          "██████", 
          "█     ", 
          "█     ", 
          "██████"],

    "3": ["██████", 
          "     █", 
          "██████", 
          "     █", 
          "     █", 
          "██████"],

    "4": ["█    █", 
          "█    █", 
          "██████", 
          "     █", 
          "     █", 
          "     █"],

    "5": ["██████", 
          "█     ", 
          "██████", 
          "     █", 
          "     █", 
          "██████"],

    "6": ["██████", 
          "█     ", 
          "██████", 
          "█    █", 
          "█    █", 
          "██████"],

    "7": ["██████", 
          "     █", 
          "    █ ", 
          "   █  ", 
          "  █   ", 
          "  █   "],

    "8": ["██████", 
          "█    █", 
          "██████", 
          "█    █", 
          "█    █", 
          "██████"],

    "9": ["██████", 
          "█    █", 
          "██████", 
          "     █", 
          "     █", 
          "██████"],
          
    ":": ["      ", 
          "  ██  ", 
          "  ██  ", 
          "      ", 
          "  ██  ", 
          "  ██  "],
}

# SECONDS FONT: 3x5 compact
DIGIT_SECONDS = {
    "0": ["██████", 
          "█    █", 
          "█    █", 
          "█    █", 
          "█    █", 
          "██████"],

    "1": ["  ██  ", 
          "████  ", 
          "  ██  ", 
          "  ██  ", 
          "  ██  ", 
          "██████"],

    "2": ["██████", 
          "     █", 
          "██████", 
          "█     ", 
          "█     ", 
          "██████"],

    "3": ["██████", 
          "     █", 
          "██████", 
          "     █", 
          "     █", 
          "██████"],

    "4": ["█    █", 
          "█    █", 
          "██████", 
          "     █", 
          "     █", 
          "     █"],

    "5": ["██████", 
          "█     ", 
          "██████", 
          "     █", 
          "     █", 
          "██████"],

    "6": ["██████", 
          "█     ", 
          "██████", 
          "█    █", 
          "█    █", 
          "██████"],

    "7": ["██████", 
          "     █", 
          "    █ ", 
          "   █  ", 
          "  █   ", 
          "  █   "],

    "8": ["██████", 
          "█    █", 
          "██████", 
          "█    █", 
          "█    █", 
          "██████"],

    "9": ["██████", 
          "█    █", 
          "██████", 
          "     █", 
          "     █", 
          "██████"],

    ":": ["      ", 
          "  ██  ", 
          "  ██  ", 
          "      ", 
          "  ██  ", 
          "  ██  "],
}

# WEATHER FONT: Simple 5x5 block digits
DIGIT_WEATHER = {
    "0": ["█████",
          "█   █",
          "█   █", 
          "█   █", 
          "█████"],
    "1": ["  ██ ",
          " ███ ",
          "  ██ ", 
          "  ██ ", 
          "█████"],

    "2": ["█████", 
          "    █", 
          "█████", 
          "█    ", 
          "█████"],

    "3": ["█████", 
          "    █", 
          "█████", 
          "    █", 
          "█████"],

    "4": ["█   █", 
          "█   █", 
          "█████", 
          "    █", 
          "    █"],

    "5": ["█████", 
          "█    ", 
          "█████", 
          "    █", 
          "█████"],

    "6": ["█████", 
          "█    ", 
          "█████", 
          "█   █", 
          "█████"],

    "7": ["█████", 
          "    █", 
          "   █ ", 
          "  █  ", 
          " █   "],

    "8": ["█████", 
          "█   █", 
          "█████", 
          "█   █", 
          "█████"],

    "9": ["█████", 
          "█   █", 
          "█████", 
          "    █", 
          "█████"],
}

# CALENDAR FONT: 3x5 compact for grid
DIGIT_CALENDAR = {
    "0": ["███", 
          "█ █", 
          "█ █", 
          "█ █", 
          "███"],

    "1": ["█ ", 
          "███", 
          "█ ", 
          "█ ", 
          "███"],

    "2": ["███",
          "  █", 
          "███", 
          "█  ", 
          "███"],

    "3": ["███", 
          "  █", 
          "███", 
          "  █", 
          "███"],

    "4": ["█ █", 
          "█ █", 
          "███", 
          "  █", 
          "  █"],

    "5": ["███", 
          "█  ", 
          "███", 
          "  █", 
          "███"],

    "6": ["███", 
          "█  ", 
          "███", 
          "█ █", 
          "███"],

    "7": ["███",
          "  █", 
          " █ ", 
          " █ ", 
          " █ "],

    "8": ["███", 
          "█ █", 
          "███", 
          "█ █", 
          "███"],

    "9": ["███", 
          "█ █", 
          "███", 
          "  █", 
          "███"],
}

# Weather condition mapping from Open-Meteo weather codes
WEATHER_CODE = {
    0: "Clear", #day-sunny
    1: "Mainly clear",# day-sunny-overcast
    2: "Partly cloudy", # day-sunny-overcast
    3: "Overcast", #wi:day-cloudy-high
    45: "Fog", #wi:fog
    48: "Rime fog",
    51: "Light drizzle",
    53: "Drizzle",
    55: "Heavy drizzle",
    56: "Light freezing drizzle",
    57: "Heavy freezing drizzle",
    61: "Light rain",
    63: "Rain",
    65: "Heavy rain",
    66: "Light freezing rain",
    67: "Heavy freezing rain",
    71: "Light snow",
    73: "Snow",
    75: "Heavy snow",
    77: "Snow grains",
    80: "Light rain showers",
    81: "Rain showers",
    82: "Violent rain showers",
    85: "Light snow showers",
    86: "Heavy snow showers",
    95: "Thunderstorm",
    96: "Thunderstorm w/ hail",
    99: "Thunderstorm w/ heavy hail",
}

# Simple ASCII icons for conditions
CONDITION_ICONS = {
    "Clear": "☀",
    "Mainly clear": "⛅",
    "Partly cloudy": "⛅",
    "Overcast": "                                                                           "
"                                              ███████████                 "
"                                           ████████████                   "
"                                         ███████████████                  " 
"                            ████████████████████     ████                 " 
"                         ████████████████████          ███                " 
"                       ███████████████████████          ███               " 
"                     █████████         ████████          ████             " 
"                    ███████               ██████           █████          " 
"                    ██████                 ██████            █████        " 
"                  ███████                   ███████████      ███████      " 
"               █████████                     ███████████████████          " 
"             ███████████                     ██████████████████           " 
"           ████████                                  █████████            " 
"           ██████                                      ███████            " 
"          ██████                                         █████            " 
"          █████                                          ██████           " 
"          █████             ████             ████        ██████           " 
"          █████            █████            █████        █████            " 
"          ███████          █████           ██████       ██████            " 
"           ████████        ████             ████      ███████             " 
"            ███████████           ████          ███████████               " 
"              █████████  █████    █████   █████  █████████                " 
"                 ██████  █████   ██████   █████  ███████                  " 
"                                 █████                                    " 
"                        █████           █████                             " 
"                       ██████   ████    █████                             " 
"                        ████    ████    █████                             " 
"                                                                          " 
"                              █████                                       " 
"                              █████                                       " 
"                              █████                                       " 
"                               ██                                         ",
    "Fog": "🌫",
    "Rime fog": "🌫",
    "Drizzle": "🌧",
    "Rain": "🌧",
    "Heavy rain": "🌧",
    "Snow": "🌨",
    "Thunderstorm": "⛈",
}


@dataclass
class WeatherData:
    temp: Optional[float] = None
    condition: Optional[str] = None
    condition_icon: Optional[str] = None
    high: Optional[float] = None
    low: Optional[float] = None
    updated_at: Optional[dt.datetime] = None
    error: Optional[str] = None


def c_to_f(c: Optional[float]) -> Optional[float]:
    if c is None:
        return None
    return (c * 9.0 / 5.0) + 32.0


def f_round(x: Optional[float]) -> Optional[int]:
    if x is None:
        return None
    return int(round(x))


def get_temp_str(temp_f: Optional[float]) -> str:
    if temp_f is None:
        return "--"
    if UNITS == "C":
        temp_c = (temp_f - 32) * 5.0 / 9.0
        return f"{int(round(temp_c))}°C"
    return f"{int(round(temp_f))}°F"


def get_temp_symbol() -> str:
    try:
        test = "°"
        return "°"
    except:
        return "deg"


def fetch_weather(lat: float, lon: float, tz: str, timeout_s: int = 8) -> WeatherData:
    url = (
        "https://api.open-meteo.com/v1/forecast"
        f"?latitude={lat}&longitude={lon}"
        "&current=temperature_2m,weather_code"
        "&daily=temperature_2m_max,temperature_2m_min,weather_code"
        f"&timezone={tz}"
        "&temperature_unit=celsius"
    )

    wd = WeatherData()
    try:
        r = requests.get(url, timeout=timeout_s)
        r.raise_for_status()
        data = r.json()

        cur = data.get("current", {})
        daily = data.get("daily", {})

        temp_c = cur.get("temperature_2m")
        code = cur.get("weather_code")
        condition = WEATHER_CODE.get(code, f"Code {code}")

        highs = daily.get("temperature_2m_max", [])
        lows = daily.get("temperature_2m_min", [])
        today_high_c = highs[0] if highs else None
        today_low_c = lows[0] if lows else None

        temp = temp_c
        high = today_high_c
        low = today_low_c

        if UNITS == "F":
            temp = c_to_f(temp_c)
            high = c_to_f(today_high_c)
            low = c_to_f(today_low_c)

        wd.temp = temp
        wd.condition = condition
        wd.condition_icon = CONDITION_ICONS.get(condition, "○")
        wd.high = high
        wd.low = low
        wd.updated_at = dt.datetime.now()
        wd.error = None
        return wd
    except Exception as e:
        wd.error = str(e)
        wd.updated_at = dt.datetime.now()
        return wd


# -----------------------------
# Drawing utilities
# -----------------------------
def get_border_chars():
    if USE_ASCII_BORDERS:
        return "+", "+", "-", "-", "|", "|"
    return "┌", "┐", "└", "┘", "─", "│"


def safe_addstr(stdscr, y: int, x: int, s: str, attr=0):
    h, w = stdscr.getmaxyx()
    if y < 0 or y >= h or x >= w:
        return
    max_len = max(0, w - x - 1)
    if max_len <= 0:
        return
    stdscr.addnstr(y, x, s[:max_len], max_len, attr)


def draw_box(stdscr, y: int, x: int, h: int, w: int, title: str = ""):
    if h < 2 or w < 2:
        return
    tl, tr, bl, br, h_line, v_line = get_border_chars()

    safe_addstr(stdscr, y, x, tl + h_line * (w - 2) + tr)
    safe_addstr(stdscr, y + h - 1, x, bl + h_line * (w - 2) + br)

    for i in range(1, h - 1):
        safe_addstr(stdscr, y + i, x, v_line)
        safe_addstr(stdscr, y + i, x + w - 1, v_line)

    if title and w > len(title) + 4:
        safe_addstr(stdscr, y, x + 2, title[:w - 4])


def scale_glyph(glyph_lines: List[str], sx: int, sy: int) -> List[str]:
    out = []
    for line in glyph_lines:
        scaled_line = "".join(ch * sx for ch in line)
        for _ in range(sy):
            out.append(scaled_line)
    return out


def render_scaled(font_dict, text: str, max_w: int, max_h: int, spacing: str = "  ", max_scale: int = 2) -> Tuple[List[str], int, int]:
    """Generic renderer that scales a font to fit available space.
    
    Args:
        font_dict: Dictionary of digit glyphs
        text: Text to render
        max_w: Maximum width available
        max_h: Maximum height available  
        spacing: String between digits
        max_scale: Maximum scaling factor (default 2x to prevent huge characters)
    """
    base = [font_dict.get(ch, font_dict[list(font_dict.keys())[0]]) for ch in text]
    base_h = len(base[0])
    base_w = max(len(spacing.join(g[row] for g in base)) for row in range(base_h))

    # Find best scale - constrain to prevent massive characters
    best_scale = (1, 1)
    for sy in range(max_scale, 0, -1):
        for sx in range(max_scale, 0, -1):
            h = base_h * sy
            w = base_w * sx
            if w <= max_w and h <= max_h:
                best_scale = (sx, sy)
                break
        if best_scale != (1, 1):
            break

    sx, sy = best_scale
    glyphs = [scale_glyph(g, sx, sy) for g in base]
    H = len(glyphs[0])

    lines = []
    for row in range(H):
        lines.append(spacing.join(g[row] for g in glyphs))

    height = len(lines)
    width = max(len(l) for l in lines) if lines else 0
    return lines, height, width


def render_clock(max_w: int, max_h: int) -> callable:
    """Return a renderer for the clock using DIGIT_CLOCK font."""
    def render(time_str: str) -> Tuple[List[str], int, int]:
        return render_scaled(DIGIT_CLOCK, time_str, max_w, max_h, "  ", max_scale=3)
    return render


def render_seconds(max_w: int, max_h: int) -> callable:
    """Return a renderer for seconds using DIGIT_SECONDS font."""
    def render(sec_str: str) -> Tuple[List[str], int, int]:
        return render_scaled(DIGIT_SECONDS, sec_str, max_w, max_h, " ", max_scale=2)
    return render


def render_weather_temp(max_w: int, max_h: int) -> callable:
    """Return a renderer for temperature using DIGIT_WEATHER font."""
    def render(temp_str: str) -> Tuple[List[str], int, int]:
        # Use moderate scaling (1-2x) for readable digits
        result = render_scaled(DIGIT_WEATHER, temp_str, max_w, max_h, " ", max_scale=2)
        lines, h, w = result
        return [line + get_temp_symbol() for line in lines], h, w + len(get_temp_symbol())
    return render


def render_calendar_day(max_w: int, max_h: int) -> callable:
    """Return a renderer for calendar dates using DIGIT_CALENDAR font."""
    def render(day_str: str) -> Tuple[List[str], int, int]:
        return render_scaled(DIGIT_CALENDAR, day_str, max_w, max_h, "", max_scale=1)
    return render


# -----------------------------
# Zone drawing functions
# -----------------------------

# Unicode weather icons (climacon style)
WEATHER_ICONS = {
    "Clear": "☀",
    "Mainly clear": "⛅",
    "Partly cloudy": "⛅",
    "Overcast": "☁",
    "Fog": "🌫",
    "Rime fog": "🌫",
    "Light drizzle": "🌧",
    "Drizzle": "🌧",
    "Heavy drizzle": "🌧",
    "Freezing drizzle": "🌧",
    "Light rain": "🌧",
    "Rain": "🌧",
    "Heavy rain": "🌧",
    "Freezing rain": "🌧",
    "Light snow": "🌨",
    "Snow": "🌨",
    "Heavy snow": "❄",
    "Snow grains": "🌨",
    "Light rain showers": "🌦",
    "Rain showers": "🌦",
    "Violent rain showers": "⛈",
    "Snow showers": "🌨",
    "Thunderstorm": "⛈",
    "Thunderstorm w/ hail": "⛈",
    "Thunderstorm w/ heavy hail": "⛈",
}

def get_weather_icon(condition: str) -> str:
    if not condition:
        return "?"
    condition_lower = condition.lower()
    if "clear" in condition_lower or "sun" in condition_lower:
        return "☀"
    if "cloud" in condition_lower and "part" in condition_lower:
        return "⛅"
    if "cloud" in condition_lower:
        return "☁"
    if "rain" in condition_lower or "drizzle" in condition_lower:
        return "🌧"
    if "snow" in condition_lower or "ice" in condition_lower or "sleet" in condition_lower:
        return "❄"
    if "fog" in condition_lower or "mist" in condition_lower or "haze" in condition_lower:
        return "🌫"
    if "thunder" in condition_lower or "storm" in condition_lower:
        return "⛈"
    return "☁"


def draw_weather_header(stdscr, y: int, x: int, h: int, w: int, weather: WeatherData):
    if h < 6 or w < 30:
        return

    cond = weather.condition or "Unknown"

    # Calculate widths for split layout
    left_section_w = w // 2 - 2
    right_section_w = w // 2 - 2
    right_start_x = x + w // 2

    # ===== LEFT SIDE: Large Temperature =====
    if not weather.error and weather.temp is not None:
        temp_val = f_round(weather.temp)
        if temp_val is not None:
            render_temp = render_weather_temp(left_section_w - 2, h - 4)
            temp_lines, temp_h_actual, temp_w_actual = render_temp(str(temp_val))

            # Center temp vertically in left portion
            start_y = y + max(1, (h - temp_h_actual) // 2)
            start_x = x + 2 + max(0, (left_section_w - 2 - temp_w_actual) // 2)

            for i, line in enumerate(temp_lines):
                if start_y + i < y + h - 1:
                    safe_addstr(stdscr, start_y + i, start_x, line, curses.A_BOLD)

    # ===== RIGHT SIDE: Icon + Condition =====
    icon = get_weather_icon(weather.condition or "")

    # Draw large icon centered in right section (bigger)
    icon_str = (icon + " ") * 3  # 3 icons wide
    icon_start_x = right_start_x + max(0, (right_section_w - len(icon_str)) // 2)
    icon_start_y = y + 1
    
    # Draw icon in larger size (multiple rows)
    for i in range(3):
        safe_addstr(stdscr, icon_start_y + i, icon_start_x, icon_str, curses.A_BOLD)

    # Condition text below icon
    cond_y = y + 4
    if cond_y < y + h - 2:
        cond_start_x = right_start_x + max(0, (right_section_w - len(cond)) // 2)
        safe_addstr(stdscr, cond_y, cond_start_x, cond, curses.A_BOLD)

    # ===== BOTTOM: High/Low =====
    if h >= 6:
        hilo_str = f"H:{get_temp_str(weather.high)}  L:{get_temp_str(weather.low)}"
        hilo_x = x + max(0, (w - len(hilo_str)) // 2)
        safe_addstr(stdscr, y + h - 2, hilo_x, hilo_str, curses.A_DIM)


def draw_clock_zone(stdscr, y: int, x: int, h: int, w: int, now: dt.datetime):
    if h < 10 or w < 20:
        safe_addstr(stdscr, y + h // 2, x + (w - 12) // 2, "Terminal too small", curses.A_BOLD)
        return

    # Main clock HH:MM using clock font
    main_time = now.strftime("%H:%M")
    render_time = render_clock(w - 4, h - 4)
    clock_lines, clock_h, clock_w = render_time(main_time)

    # Center vertically and horizontally
    start_y = y + max(0, (h - clock_h) // 2)
    start_x = x + max(0, (w - clock_w) // 2)

    for i, line in enumerate(clock_lines):
        if start_y + i < y + h:
            safe_addstr(stdscr, start_y + i, start_x, line, curses.A_BOLD)

    # Seconds below using seconds font
    sec = now.strftime("%S")
    render_sec = render_seconds(w // 3, h // 4)
    sec_lines, sec_h, sec_w = render_sec(sec)

    sec_y = start_y + clock_h + 1
    sec_x = x + max(0, (w - sec_w) // 2)
    if sec_y + sec_h < y + h:
        for i, line in enumerate(sec_lines):
            if sec_y + i < y + h:
                safe_addstr(stdscr, sec_y + i, sec_x, line, curses.A_DIM)


def draw_calendar_zone(stdscr, y: int, x: int, h: int, w: int, now: dt.datetime):
    if h < 12 or w < 25:
        safe_addstr(stdscr, y + h // 2, x + (w - 12) // 2, "Terminal too small", curses.A_BOLD)
        return

    # Calculate column width to fill available space
    col_width = max(4, w // 7)
    total_grid_w = 7 * col_width
    grid_offset_x = x + max(0, (w - total_grid_w) // 2)

    # Month header
    month_year = now.strftime("%B %Y")
    header_y = y + 1
    safe_addstr(stdscr, header_y, x + max(0, (w - len(month_year)) // 2), month_year, curses.A_BOLD)

    # Weekday headers
    weekday_y = y + 3
    if MONDAY_FIRST:
        weekdays = ["M", "T", "W", "T", "F", "S", "S"]
    else:
        weekdays = ["S", "M", "T", "W", "T", "F", "S"]

    for i, day in enumerate(weekdays):
        col_x = grid_offset_x + i * col_width + (col_width // 2) - 1
        safe_addstr(stdscr, weekday_y, col_x, day, curses.A_BOLD | curses.A_UNDERLINE)

    # Get calendar data
    first_of_month = now.replace(day=1)
    if MONDAY_FIRST:
        start_weekday = first_of_month.weekday()
    else:
        start_weekday = (first_of_month.weekday() + 1) % 7

    if now.month == 12:
        next_month = dt.datetime(now.year + 1, 1, 1)
    else:
        next_month = dt.datetime(now.year, now.month + 1, 1)
    days_in_month = (next_month - dt.timedelta(days=1)).day

    # Draw calendar grid - use regular text, centered in columns
    grid_start_y = weekday_y + 1
    day = 1

    for week in range(6):
        row_y = grid_start_y + week
        if row_y >= y + h - 1:
            break

        for dow in range(7):
            col_x = grid_offset_x + dow * col_width + 1

            if week == 0 and dow < start_weekday:
                continue

            if day > days_in_month:
                break

            day_str = f"{day:2}"
            is_today = (day == now.day)

            if is_today:
                safe_addstr(stdscr, row_y, col_x, f"[{day:>2}]", curses.A_REVERSE | curses.A_BOLD)
            else:
                safe_addstr(stdscr, row_y, col_x, day_str)

            day += 1


def draw_footer(stdscr, y: int, x: int, w: int, weather: WeatherData):
    # Left: Updated time
    if weather.updated_at:
        updated_str = f"Updated: {weather.updated_at.strftime('%H:%M')}"
    else:
        updated_str = "Updated: --:--"

    # Right: Exit hint
    exit_str = "Ctrl+C to exit"

    safe_addstr(stdscr, y, x, updated_str, curses.A_DIM)

    exit_x = x + max(0, w - len(exit_str) - 1)
    safe_addstr(stdscr, y, exit_x, exit_str, curses.A_DIM)


# -----------------------------
# Layout computation
# -----------------------------
def compute_layout(h: int, w: int):
    weather_h = max(8, min(12, h // 10))
    calendar_h = max(12, h // 3)
    clock_y = weather_h
    clock_h = h - calendar_h - weather_h - 1

    return {
        'weather': (0, 0, weather_h, w),
        'clock': (clock_y, 0, clock_h, w),
        'calendar': (weather_h + clock_h, 0, calendar_h, w),
    }


# -----------------------------
# Main loop
# -----------------------------
class ResizeFlag:
    changed = False


def _sigwinch_handler(signum, frame):
    ResizeFlag.changed = True


def run(stdscr):
    curses.curs_set(0)
    stdscr.nodelay(True)
    stdscr.timeout(100)

    signal.signal(signal.SIGWINCH, _sigwinch_handler)

    weather = WeatherData(error="Initializing...")
    last_weather_fetch = 0.0

    while True:
        now = dt.datetime.now()

        # Weather refresh
        tnow = time.time()
        if tnow - last_weather_fetch > WEATHER_REFRESH_SECONDS:
            weather = fetch_weather(LATITUDE, LONGITUDE, TIMEZONE)
            last_weather_fetch = tnow

        # Handle resize
        if ResizeFlag.changed:
            ResizeFlag.changed = False
            try:
                if curses.is_term_resized(*stdscr.getmaxyx()):
                    curses.resizeterm(*stdscr.getmaxyx())
            except curses.error:
                pass

        # Clear screen
        stdscr.erase()
        H, W = stdscr.getmaxyx()

        # Debug: print terminal size
        # safe_addstr(stdscr, 0, 0, f"Size: {W}x{H}")

        # Check minimum size - lowered for testing
        min_h, min_w = 15, 30
        if H < min_h or W < min_w:
            msg = f"Terminal too small ({W}x{H}). Need {min_w}x{min_h}"
            safe_addstr(stdscr, H // 2, max(0, (W - len(msg)) // 2), msg, curses.A_BOLD)
            stdscr.refresh()
            time.sleep(1)
            continue

        # Compute layout zones - 30%/30%/40% split with footer
        avail_h = H - 1  # Reserve 1 line for footer
        weather_h = max(4, int(avail_h * 0.30))
        clock_h = max(4, int(avail_h * 0.30))
        calendar_h = avail_h - weather_h - clock_h

        wy, wx = 0, 0
        cy, cx = weather_h, 0
        cly, clx = weather_h + clock_h, 0

        # Draw zones
        draw_weather_header(stdscr, wy, wx, weather_h, W, weather)
        draw_clock_zone(stdscr, cy, cx, clock_h, W, now)
        draw_calendar_zone(stdscr, cly, clx, calendar_h, W, now)

        # Footer
        draw_footer(stdscr, H - 1, 0, W, weather)

        stdscr.refresh()

        # Handle input
        try:
            ch = stdscr.getch()
            if ch == ord('q') or ch == ord('Q'):
                break
            elif ch == 3:  # Ctrl+C
                break
        except curses.error:
            pass

        time.sleep(CLOCK_TICK_SECONDS)


def main():
    # Set up terminal properly
    import os
    os.environ.setdefault('TERM', 'xterm-256color')
    
    try:
        # Try alternate screen first
        curses.wrapper(run)
    except curses.error as e:
        print(f"Curses error: {e}")
        print("Try running in a different terminal or set TERM=xterm")
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
