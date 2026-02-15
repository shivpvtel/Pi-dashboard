import curses, time

CLOUDS = [
    ["     _ _", "  _(     )__", " (_   _    _)", "   (_) (_)  "],
    ["      _ _", "   __(     )_", "  (_   _    _)", "    (_) (_)  "],
]
WIND = ["~ ~ ~", " ~ ~ ~", "  ~ ~ ~"]

def draw(stdscr):
    curses.curs_set(0)
    stdscr.nodelay(True)

    x = 0
    frame = 0
    while True:
        stdscr.erase()
        h, w = stdscr.getmaxyx()

        cloud = CLOUDS[frame]
        cx = x - 20
        cy = 2

        # draw cloud with clipping
        for i, line in enumerate(cloud):
            yy = cy + i
            if 0 <= yy < h:
                start = max(0, cx)
                cut_left = max(0, -cx)
                if start < w:
                    stdscr.addstr(yy, start, line[cut_left:cut_left + (w - start)])

        # wind moves faster
        wx = (x * 2) % (w + 10) - 10
        for i, line in enumerate(WIND):
            yy = 10 + i
            if 0 <= yy < h:
                start = max(0, wx)
                cut_left = max(0, -wx)
                if start < w:
                    stdscr.addstr(yy, start, line[cut_left:cut_left + (w - start)])

        stdscr.refresh()

        # quit on q
        ch = stdscr.getch()
        if ch == ord('q'):
            break

        x = (x + 1) % (w + 20)
        frame ^= 1
        time.sleep(0.08)

curses.wrapper(draw)
