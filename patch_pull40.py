#!/usr/bin/env python3
"""Pullback profit lock arms at peak +0.40R. The stop stays at +0.25R. Daily is not locked here."""
import os
import shutil
import py_compile

TARGET = "main.py"
BACKUP = "main.py.bak_pull40"

CFG_OLD = "    PROFIT_LOCK_PEAK_R = 0.50\n"
CFG_NEW = "    PROFIT_LOCK_PEAK_R = 0.40\n"

DOC = '''    """At +0.50R park the exchange stop at +0.25R. A prior entry lock may be raised, never lowered."""
'''
DOC_NEW = '''    """At +0.50R park the exchange stop at +0.25R. A prior entry lock may be raised, never lowered."""
    if trade.get("daily_carry"):
        return
'''


def fail(msg):
    shutil.copy2(BACKUP, TARGET)
    print(msg)
    print(f"restored from {BACKUP} — bot file was not changed")


def main():
    if not os.path.exists(TARGET):
        print(f"STOPPED missing {TARGET}")
        return
    shutil.copy2(TARGET, BACKUP)
    text = open(TARGET, encoding="utf-8").read().replace("\r\n", "\n").replace("\r", "\n")
    if "PROFIT_LOCK_PEAK_R = 0.40" in text and "if trade.get(\"daily_carry\"):" in text:
        # the daily guard may exist elsewhere; only skip if the peak is already 0.40
        fail("STOPPED pullback 0.40 lock is already in this file")
        return
    n = text.count(CFG_OLD)
    if n != 1:
        fail(f"STOPPED peak count={n}")
        return
    text = text.replace(CFG_OLD, CFG_NEW, 1)
    if DOC_NEW not in text:
        if text.count(DOC) != 1:
            fail(f"STOPPED daily-guard count={text.count(DOC)}")
            return
        text = text.replace(DOC, DOC_NEW, 1)
    open(TARGET, "w", encoding="utf-8").write(text)
    try:
        py_compile.compile(TARGET, doraise=True)
    except Exception as e:
        fail(f"STOPPED compile: {e}")
        return
    print("DONE pieces=1")
    print(f"backup={BACKUP}")


if __name__ == "__main__":
    main()
