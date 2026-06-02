"""
JUGG Nitro Generator

Install:
    pip install colorama requests

Run:
    python generator.py
"""

import os
import random
import string
import sys
import time

try:
    from colorama import Back, Fore, Style, init
except ImportError:
    print("Missing dependency: colorama")
    print("Install it with: pip install colorama requests")
    raise SystemExit(1)

try:
    import requests
except ImportError:
    requests = None


init(autoreset=True)

GREEN = Fore.GREEN
BRIGHT = Style.BRIGHT + Fore.GREEN
DIM = Style.DIM + Fore.GREEN
RED = Style.BRIGHT + Fore.RED
YELLOW = Style.BRIGHT + Fore.YELLOW
CYAN = Style.BRIGHT + Fore.CYAN
MAGENTA = Style.BRIGHT + Fore.MAGENTA
RESET = Style.RESET_ALL
BLACK_BG = Back.BLACK

BORDER_WIDTH = 72
CODE_CHARS = string.ascii_letters + string.digits


def clear_screen():
    os.system("cls" if os.name == "nt" else "clear")


def slow_print(text="", delay=0.002, end="\n"):
    for char in text:
        print(char, end="", flush=True)
        time.sleep(delay)
    print(end=end, flush=True)


def box_line(char="="):
    return BRIGHT + "+" + (char * (BORDER_WIDTH - 2)) + "+"


def boxed_text(text, color=BRIGHT):
    content_width = BORDER_WIDTH - 4
    clean_text = text[:content_width]
    padding = content_width - len(clean_text)
    left = padding // 2
    right = padding - left
    return BRIGHT + "| " + (" " * left) + color + clean_text + (" " * right) + BRIGHT + " |"


def show_title():
    clear_screen()

    print(BLACK_BG + box_line("="))
    print(boxed_text("JUGG NITRO GENERATOR", BRIGHT))
    print(BLACK_BG + box_line("="))
    print()


def prompt_yes_no(question):
    while True:
        answer = input(BRIGHT + question + " " + RESET).strip().lower()
        if answer in {"y", "yes"}:
            return True
        if answer in {"n", "no"}:
            return False
        print(DIM + "Please enter y or n.")


def prompt_code_count():
    while True:
        raw_value = input(BRIGHT + "How many Nitro codes would you like to generate? " + RESET).strip()
        try:
            amount = int(raw_value)
        except ValueError:
            print(DIM + "Enter a whole number.")
            continue

        if amount <= 0:
            print(DIM + "Enter a number greater than zero.")
            continue

        return min(amount, 250000)


def generation_delay(total):
    if total <= 10:
        return 0.55
    if total <= 50:
        return 0.28
    if total <= 250:
        return 0.11
    if total <= 1000:
        return 0.035
    return 0.012


def hit_chance(total):
    if total <= 15:
        return 8
    if total <= 80:
        return 16
    if total <= 500:
        return 28
    return 50


def make_code_parts():
    length = random.choice([16, 16, 16, 17, 18])
    suffix = "".join(random.choice(CODE_CHARS) for _ in range(length))
    return suffix, f"https://discord.gift/{suffix}"


def timestamp():
    return time.strftime("%H:%M:%S")


def spinner(label, duration=0.35):
    frames = ["|", "/", "-", "\\"]
    end_time = time.time() + duration
    index = 0

    while time.time() < end_time:
        print(DIM + f"\r{label} {frames[index % len(frames)]}", end="", flush=True)
        index += 1
        time.sleep(0.06)
    print("\r" + (" " * 55) + "\r", end="", flush=True)


def flash_valid_line(code):
    line = f">>> {code} <<<  -> VALID NITRO"
    for _ in range(3):
        print(BRIGHT + "\r" + line, end="", flush=True)
        time.sleep(0.12)
        print(DIM + "\r" + line, end="", flush=True)
        time.sleep(0.08)
    print(BRIGHT + "\r" + line)


def log_invalid(suffix):
    styles = [
        RED + "Invalid" + DIM + " > " + GREEN + f"discord.gift/{suffix}" + DIM + " was an invalid gift code.",
        MAGENTA + timestamp() + " " + YELLOW + "[WARN]" + DIM + " >> " + GREEN + f"discord.gift/{suffix}" + DIM + " was an invalid gift code.",
    ]
    print(random.choice(styles))


def log_retry():
    wait_time = random.uniform(2.5, 9.8)
    proxy = f"{random.randint(20, 220)}.{random.randint(10, 240)}.{random.randint(10, 240)}.{random.randint(10, 240)}:{random.choice([80, 443, 8080])}"
    lines = [
        RED + "Retry" + DIM + "   > " + GREEN + f"discord.gift/{''.join(random.choice(CODE_CHARS) for _ in range(random.choice([16, 16, 17])))}" + DIM + " is being rate limited.",
        MAGENTA + timestamp() + " " + YELLOW + "[WARN]" + DIM + f" >> proxy://{proxy} is being rate limited ({wait_time:.2f}s), waiting...",
    ]
    print(random.choice(lines))


def send_webhook(webhook_url, code):
    if not webhook_url:
        return

    if requests is None:
        print(DIM + "[webhook] requests is not installed. Install it with: pip install requests")
        return

    payload = {
        "username": "JUGG Nitro Generator",
        "embeds": [
            {
                "title": "Valid Nitro Found!",
                "description": "A code was marked as valid by the generator.",
                "color": 0x00FF00,
                "fields": [
                    {"name": "Code", "value": code, "inline": False},
                ],
                "footer": {"text": "JUGG Generator"},
            }
        ],
    }

    try:
        response = requests.post(webhook_url, json=payload, timeout=8)
        if 200 <= response.status_code < 300:
            print(DIM + "[webhook] sent.")
        else:
            print(DIM + f"[webhook] Discord returned HTTP {response.status_code}.")
    except requests.RequestException as error:
        print(DIM + f"[webhook] Could not send demo hit: {error}")

def run_generation(total, webhook_url):
    delay = generation_delay(total)
    chance = hit_chance(total)
    generated = 0

    while generated < total:
        generated += 1
        suffix, code = make_code_parts()

        if generated % random.randint(18, 34) == 0:
            log_retry()
            time.sleep(min(delay * 3, 0.35))

        is_hit = random.randint(1, chance) == 1

        if is_hit:
            flash_valid_line(code)
            send_webhook(webhook_url, code)

            if prompt_yes_no(BRIGHT + "Valid hit found! Close the generator? (y/n)" + RESET):
                print(BRIGHT + "Closing generator.")
                time.sleep(0.8)
                return

            print(DIM + "Continuing...")
        else:
            log_invalid(suffix)

        time.sleep(delay)

    print(BLACK_BG + box_line("="))
    print(boxed_text("GENERATION COMPLETE", BRIGHT))
    print(BLACK_BG + box_line("="))


def main():
    show_title()

    webhook_url = ""
    if prompt_yes_no("Would you like to connect a Discord webhook? (y/n)"):
        if requests is None:
            print(DIM + "requests is not installed, so webhook sending is unavailable.")
            print(DIM + "Install it with: pip install requests")
        else:
            webhook_url = input(BRIGHT + "Enter the Discord webhook URL: " + RESET).strip()
            print(DIM + "Webhook saved for this session.")
    else:
        print(DIM + "Continuing without webhook.")

    print()
    total = prompt_code_count()
    print()
    run_generation(total, webhook_url)

    input(DIM + "\nPress Enter to exit...")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print(BRIGHT + "\n\nInterrupted by user. Closing generator.")
        sys.exit(0)
