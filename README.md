# Keystroke — Local Typing Speed Test

A small, dependency-light command-line typing speed game inspired by Monkeytype. It presents short passages from a bundled corpus, measures WPM and accuracy in real time, and shows a graded result screen at the end of each round.

**Overview**

This repository contains a compact Python CLI app that runs a typing speed test using terminal colors and live per-character feedback. Texts are stored in `texts.json` and the runner is implemented in `main.py`.

**Why I Built This**

I built this project because I wanted a fast, local tool to practice touch-typing without relying on a browser or online services. Existing CLI typing tools I found were either heavyweight, required many dependencies, or were tailored to Windows/Unix only in ways that made them hard to adapt. I wanted something minimal that I could read, tweak, and extend quickly — for example to add custom text lists or change scoring. This project solves the pain of: quick, offline practice; easy customization of texts; and fast visual feedback (WPM, accuracy, grade) in a single, readable Python file.

**Features**

- **Live per-character feedback**: Highlights typed characters in green/red and shows the next target character underlined.
	- Why it matters: immediate visual feedback helps identify mistakes as you type.
	- User benefit: improves learning speed and awareness of recurring errors.

- **WPM and accuracy tracking**: Computes words-per-minute and accuracy in real time and shows them on the HUD.
	- Why it matters: objective metrics let you measure progress over time.
	- User benefit: quick performance snapshot and motivation to improve.

- **Graded results screen**: After each round you receive a grade (A+..F) based on WPM with a concise summary of stats.
	- Why it matters: gamifies practice and provides a simple performance target.
	- User benefit: clear encouragement and an easy way to compare runs.

- **Small, editable corpus**: `texts.json` stores sample prompts which you can replace with your own passages.
	- Why it matters: lets you practice on domain-specific text (code, docs, prose).
	- User benefit: tailor practice to real-world typing needs.

- **Single-file core**: The main logic is contained in `main.py` for easy reading and modification.
	- Why it matters: lowers the barrier to contribution and experimentation.
	- User benefit: learners and contributors can find and change behavior quickly.

**Architecture / How It Works**

Major components:

- `main.py` — orchestrates the app: loads texts, shows the title screen, runs the main loop and result screen.
- `texts.json` — JSON array of text prompts.
- UI functions — `draw()` and `draw_results()` handle terminal output and ANSI colorization.
- Input handler — the code uses `msvcrt.getch()` for single-char input.

Data flow:

1. `main()` calls `load_texts()` to read prompts from `texts.json`.
2. `show_title()` displays the title and waits for the user to start.
3. The main loop selects a random prompt and calls `play(text)`.
4. `play()` polls input, updates typing state (position, typed list, correct/incorrect counters), and calls `draw()` to repaint the HUD.
5. After the round finishes, `draw_results()` computes elapsed time, WPM, accuracy and presents the grade; user decides to play again or quit.

Key design decisions:

- Keep the runtime dependency-free and readable (standard library + ANSI sequences).
- Store prompts in a JSON file to simplify editing and extension.
- Use `msvcrt` for minimal per-keystroke input — this keeps the input loop simple on Windows, but requires adaptation on Unix-like systems.

**Tech Stack**

- Python 3.8+ (standard library)
- Uses `msvcrt`, `shutil`, `json`, `random`, `time`, and ANSI escape codes for color.

Note: `msvcrt` is a Windows-only module used for single-key reads. See the "Platform / Compatibility" notes under "Installation".

**Installation**

Prerequisites:

- Python 3.8 or newer installed.
- A terminal that supports ANSI colors (most modern terminals do).

Clone and run (Windows):

```bash
git clone https://github.com/nitishbhuvan/local-typing-master.git
cd local-typing-master
python main.py
```

Run on Linux / macOS (note: this repository's input uses `msvcrt` which is Windows-specific):

Option A — run as-is (may fail due to `msvcrt`):

```bash
python3 main.py
```

Option B — run on Unix by installing a small compatibility helper and editing `main.py` (recommended):

1. Install a simple getch helper:

```bash
pip install getch
```

2. Replace the `msvcrt` usage in `main.py` with `getch.getch()` (a single-line change in the input loop). Example (conceptual):

```python
# at top replace import
import getch

# in places that call msvcrt.getch(), replace with:
k = getch.getch()
```

Note: the code assumes byte-return semantics (like `msvcrt.getch()`). You may need to decode or adjust branching for control sequences on Unix.

**Quick Start**

- Launch the program with `python main.py`.
- Press Enter to start a round, type the provided text, use Backspace to correct mistakes, and press Esc to quit.

**Configuration**

- Edit `texts.json` to add or replace prompts. The file is a JSON array of strings. Each string is used as a single prompt.
- The prompt file path is resolved relative to the script location; to use a different file, you can modify `load_texts()` or call it with a path when embedding the module.

**Usage Examples**

- Start a single round (Windows):

```bash
python main.py
# Press Enter to begin; type the prompt until complete
```

- Replace prompts with a custom corpus:

```bash
cp my_prompts.json texts.json
# then run python main.py
```

Controls in-game:

- Enter: start / confirm
- Backspace: remove previous character and update correctness
- Esc: quit

**Project Structure**

```
local-typing-master/
├─ main.py         # core application (single-file runner)
├─ texts.json      # bundled prompts
└─ README.md       # this document
```

**API Documentation (if applicable)**

This project is a small CLI tool without a formal HTTP/API surface. The public Python functions you may interact with programmatically are:

- `load_texts(path=None) -> list[str]` — load and return the list of prompt strings.
- `play(text) -> dict | str` — run a play session for the supplied `text`. Returns a result dictionary on completion or the string `'quit'` when the user quits.

If you plan to embed the typing engine in another Python program, import `main.py` and call `load_texts()` and `play()` directly after adapting input handling for your environment.

**Development Setup**

1. Create a virtual environment (recommended):

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
```

2. (Optional) Install `getch` on Unix platforms for easier porting of input handling:

```bash
pip install getch
```

3. Edit `main.py` to change text sources, scoring thresholds, or grading logic.

**Testing**

This repository does not include automated tests. To validate changes manually:

1. Run `python main.py` and perform a short session.
2. Verify that WPM, accuracy and grade appear and that `Backspace` corrects counts as expected.

If you convert input handling for Unix (see Installation), test keyboard edge cases (non-printable keys, multi-byte UTF-8 characters) and timing accuracy.

**Performance Considerations**

- The app is CPU/lightweight and draws only ASCII/ANSI on the terminal; it is not resource intensive.
- For very long prompts, `draw()` performs simple string processing and splits lines by terminal width — acceptable for typical usage but not optimized for extremely long streams.

**Roadmap**

- Add cross-platform input abstraction (Windows/Unix) so the same code runs unchanged.
- Add a CLI flag to point to alternate prompt files and to set round length.
- Persist per-user stats (local JSON) and add a history/leaderboard view.
- Add support for practice modes (timed, sentence, code-snippet modes).

**Contributing**

Contributions are welcome. Suggested workflow:

1. Fork the repository and create a feature branch.
2. Add tests for any behavioral changes where applicable.
3. Open a pull request explaining the change and why it helps.

If you propose a cross-platform input change, aim to keep the public functions (`load_texts`, `play`) stable.

**License**

This project is provided under the MIT License — see the `LICENSE` file for details (or add one if you plan to publish).
