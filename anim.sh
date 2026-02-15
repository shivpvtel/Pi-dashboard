#!/usr/bin/env bash
# Simple moving cloud + wind in terminal

hide_cursor() { printf '\e[?25l'; }
show_cursor() { printf '\e[?25h'; }
cleanup() { show_cursor; tput cnorm 2>/dev/null; stty echo 2>/dev/null; }
trap cleanup EXIT

hide_cursor

W=$(tput cols)
H=$(tput lines)

cloud1="     _ _\n  _(     )__\n (_   _    _)\n   (_) (_)  "
cloud2="      _ _\n   __(     )_\n  (_   _    _)\n    (_) (_)   "

wind1="~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~"
wind2="~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~"
wind3="~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~"

x=0
toggle=0

while true; do
  tput clear

  # pick cloud frame
  if (( toggle == 0 )); then cloud="$cloud1"; else cloud="$cloud2"; fi

  # wrap x across screen
  (( x = x % (W + 20) ))
  cx=$(( x - 20 ))          # cloud starts off-screen left
  wx=$(( (x * 2) % (W + 10) - 10 ))  # wind moves faster

  # draw cloud (top-ish)
  row=2
  col=$cx
  if (( col < W && col > -30 )); then
    # move cursor and print multiline with indentation
    IFS=$'\n' read -d '' -r -a lines < <(printf "%b" "$cloud" && printf '\0')
    for i in "${!lines[@]}"; do
      r=$((row+i))
      c=$col
      if (( r >= 1 && r <= H )); then
        tput cup "$r" "$(( c<0 ? 0 : c ))"
        # clip left if off-screen
        line="${lines[$i]}"
        if (( c < 0 )); then line="${line:((-c))}"; fi
        printf "%s" "${line:0:W}"
      fi
    done
  fi

  # draw wind (lower)
  tput cup 10 "$(( wx<0 ? 0 : wx ))"
  if (( wx < 0 )); then
    printf "%s" "${wind1:((-wx))}"
  else
    printf "%s" "$wind1"
  fi

  tput cup 11 "$(( wx<0 ? 0 : wx ))"
  if (( wx < 0 )); then
    printf "%s" "${wind2:((-wx))}"
  else
    printf "%s" "$wind2"
  fi

  tput cup 12 "$(( wx<0 ? 0 : wx ))"
  if (( wx < 0 )); then
    printf "%s" "${wind3:((-wx))}"
  else
    printf "%s" "$wind3"
  fi

  # advance
  ((x+=1))
  ((toggle^=1))
  sleep 0.08
done
