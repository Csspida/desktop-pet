# Desktop Pet
![Screenshot](SCREENSHOT.png)

A small desktop pet that follows your mouse cursor around the screen. Built with Python and tkinter.

## What it does
- Walks after your cursor and keeps a short distance from it
- Its eyes follow the cursor, and it blinks and wags its tail
- Gets happy when you hover over it
- Left-click it to make it jump
- Falls asleep after about 12 seconds without mouse movement
- Right-click it to quit

## How to run
1. Install Python 3 from python.org (tick "Add python.exe to PATH")
2. Download `desktop_pet.py`
3. Run: `python desktop_pet.py`

Tested on Windows. I have not tested macOS or Linux. On Linux the pet appears inside a dark box because tkinter can't do a see-through window there.

## Settings
Near the top of `desktop_pet.py` you can change `FOLLOW_GAP`, `EASE` and `SLEEP_AFTER` to change how the pet behaves.

## About this project
This is my first project. I built it with help from an AI assistant (Claude) while learning Python and Git.
