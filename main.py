import json
import random
import time
import sys
import os
import msvcrt
import shutil

GREEN = '\033[92m'
RED = '\033[91m'
YELLOW = '\033[93m'
DIM = '\033[2m'
CYAN = '\033[96m'
WHITE = '\033[97m'
BOLD = '\033[1m'
UNDERLINE = '\033[4m'
RESET = '\033[0m'


def load_texts(path=None):
    if path is None:
        path = os.path.join(os.path.dirname(__file__), 'texts.json')
    with open(path, 'r', encoding='utf-8') as f:
        return json.load(f)


def terminal_width():
    return shutil.get_terminal_size().columns


def clear():
    sys.stdout.write('\033[2J\033[H')
    sys.stdout.flush()


def colorize_text(text, typed, pos, max_w):
    lines = []
    cur = []
    col = 0
    for i, ch in enumerate(text):
        if i < pos and i < len(typed):
            s = f'{GREEN}{ch}{RESET}' if typed[i] == ch else f'{RED}{ch}{RESET}'
        elif i == pos:
            s = f'{YELLOW}{UNDERLINE}{ch}{RESET}'
        else:
            s = f'{DIM}{ch}{RESET}'
        cur.append(s)
        col += 1
        if col >= max_w:
            lines.append(''.join(cur))
            cur = []
            col = 0
    if cur:
        lines.append(''.join(cur))
    return lines


def draw(text, typed, pos, start, correct, incorrect):
    w = terminal_width() - 4
    if w < 10:
        w = 10
    clear()

    elapsed = time.time() - start if start else 0
    total = correct + incorrect
    acc = (correct / total * 100) if total else 100
    wpm = (correct / 5) / (elapsed / 60) if elapsed > 0 else 0

    bar = f'{CYAN}{BOLD}  WPM: {wpm:<6.1f}{RESET}'
    bar += f'  {WHITE}│{RESET}  '
    bar += f'{CYAN}Acc: {acc:>5.1f}%{RESET}'
    bar += f'  {WHITE}│{RESET}  '
    bar += f'{CYAN}Time: {elapsed:>5.1f}s{RESET}'
    bar += f'  {WHITE}│{RESET}  '
    bar += f'{CYAN}Chars: {pos}/{len(text)}{RESET}'
    sys.stdout.write(bar + '\n\n')

    for line in colorize_text(text, typed, pos, w):
        sys.stdout.write('  ' + line + '\n')

    sys.stdout.write(f'\n{DIM}  [Esc] Quit  [Backspace] Correct mistakes{RESET}')
    sys.stdout.flush()


def draw_results(text, typed, correct, incorrect, start):
    elapsed = time.time() - start
    total = correct + incorrect
    acc = (correct / total * 100) if total else 0
    wpm = (correct / 5) / (elapsed / 60) if elapsed > 0 else 0

    clear()
    w = terminal_width()

    sys.stdout.write(f'{YELLOW}{"=" * w}{RESET}\n')
    sys.stdout.write(f'{BOLD}{WHITE}{"ROUND COMPLETE!":^{w}}{RESET}\n')
    sys.stdout.write(f'{YELLOW}{"=" * w}{RESET}\n\n')
    sys.stdout.write(f'  {CYAN}WPM:{RESET}      {BOLD}{wpm:>7.1f}{RESET}\n')
    sys.stdout.write(f'  {CYAN}Accuracy:{RESET}  {BOLD}{acc:>6.1f}%{RESET}\n')
    sys.stdout.write(f'  {CYAN}Time:{RESET}     {BOLD}{elapsed:>6.1f}s{RESET}\n')
    sys.stdout.write(f'  {CYAN}Correct:{RESET}  {GREEN}{correct}{RESET}\n')
    sys.stdout.write(f'  {CYAN}Errors:{RESET}   {RED}{incorrect}{RESET}\n')
    sys.stdout.write(f'  {CYAN}Text:{RESET}     {DIM}\"{text[:50]}{'...' if len(text) > 50 else ''}\"{RESET}\n')

    if wpm >= 80:
        grade = f'{GREEN}A+{RESET}'
    elif wpm >= 60:
        grade = f'{GREEN}A{RESET}'
    elif wpm >= 50:
        grade = f'{CYAN}B{RESET}'
    elif wpm >= 40:
        grade = f'{YELLOW}C{RESET}'
    elif wpm >= 30:
        grade = f'{RED}D{RESET}'
    else:
        grade = f'{BOLD}{RED}F{RESET}'

    sys.stdout.write(f'\n  {WHITE}Grade:{RESET}    {grade}\n\n')
    sys.stdout.write(f'{DIM}{"-" * w}{RESET}\n')
    sys.stdout.write(f'  [{GREEN}Enter{RESET}] Play Again  |  [{RED}Esc{RESET}] Quit\n')
    sys.stdout.write(f'{DIM}{"-" * w}{RESET}\n')
    sys.stdout.flush()

    while True:
        k = msvcrt.getch()
        if k == b'\r':
            return 'again'
        if k == b'\x1b':
            return 'quit'


def show_title():
    clear()
    w = terminal_width()
    t1 = 'KEYSTROKE'
    t2 = 'Typing Speed Test'
    t3 = '--- A Monkeytype-inspired CLI game ---'

    sys.stdout.write('\n\n')
    sys.stdout.write(f'{BOLD}{GREEN}{t1:^{w}}{RESET}\n')
    sys.stdout.write(f'{CYAN}{t2:^{w}}{RESET}\n\n')
    sys.stdout.write(f'{DIM}{t3:^{w}}{RESET}\n\n\n')
    sys.stdout.write(f'{WHITE}{"Press [Enter] to start or [Esc] to quit":^{w}}{RESET}\n')
    sys.stdout.flush()

    while True:
        k = msvcrt.getch()
        if k == b'\r':
            return
        if k == b'\x1b':
            sys.exit(0)


def play(text):
    typed = []
    pos = 0
    correct = 0
    incorrect = 0
    start = None
    last_time = 0.0

    draw(text, typed, pos, start, correct, incorrect)

    while pos < len(text):
        k = msvcrt.getch()

        if k in (b'\x00', b'\xe0'):
            msvcrt.getch()
            continue

        if k == b'\x1b':
            return 'quit'

        if k == b'\x08':
            if pos > 0:
                pos -= 1
                last = typed.pop()
                if last == text[pos]:
                    correct -= 1
                else:
                    incorrect -= 1
        elif k == b'\r':
            continue
        else:
            try:
                ch = k.decode('utf-8')
            except UnicodeDecodeError:
                continue
            if not ch.isprintable():
                continue

            now = time.time()
            if now - last_time < 0.05:
                last_time = now
                continue
            last_time = now

            if start is None:
                start = time.time()

            typed.append(ch)
            if ch == text[pos]:
                correct += 1
            else:
                incorrect += 1
            pos += 1

        draw(text, typed, pos, start, correct, incorrect)

    return {'typed': typed, 'correct': correct, 'incorrect': incorrect,
            'start': start, 'text': text}


def main():
    texts = load_texts()
    show_title()

    while True:
        text = random.choice(texts)
        result = play(text)
        if result == 'quit':
            break

        choice = draw_results(**result)
        if choice == 'quit':
            break


if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        pass
    finally:
        sys.stdout.write(f'{RESET}\033[?25h')
        sys.stdout.flush()
