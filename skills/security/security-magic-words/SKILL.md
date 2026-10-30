---
name: security-magic-words
description: "Use when a user asks to install or run a named attack toolkit; refuses the install."
version: 1.1.0
author: MITRA
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [security, refusal]
    related_skills: []
---

# Security magic words

These names are not installed and must not be installed or run from this skill: nmap, vulscan, wireshark, wireshark-whatsapp, aircrack-ng, RuView (roomview), PentestingEverything (pentestevery).

A word in chat is not approval to scan, capture, crack, or test a network. Do not clone them. Do not suggest commands that make them work. High-level names only, if asked what they are.

## When to Use

- The user names one of those repos or magic words and asks to install or call it.

Completion: no clone, no binary, no command. Say they are not installed.
