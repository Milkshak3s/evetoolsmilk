# EVE Online Timer Converter

A Python script to convert EVE Online structure timer data from a multi-line format to an organized, categorized single-line format.

## Usage

```bash
python3 convert_timers.py
```

The script reads from `input.txt` and outputs to `converted_output.txt`.

## Features

- **Parses multi-line timer entries** - Extracts date, system, region, structure type, status, and owner information
- **Automatic categorization** - Organizes timers into three sections:
  - **Defense Timer - High Priority**: Friendly structures with FINAL status (marked with `!!`)
  - **Defensive Timer - Other**: Friendly structures with non-FINAL status
  - **Offensive Timer**: Hostile structures
- **Status normalization** - Converts HULL/ARMOR to FINAL for specific structures:
  - Skyhook
  - Astrahus
  - Raitaru
  - Athanor
  - Mercenary Den
- **Missing data handling** - Uses `?` for entries without owner information

## Input Format

Multi-line entries with structure timer details (date, system, location, structure type, status, standing, owner)

## Output Format

Single-line entries organized by category:
```
2025-11-04 18:51 K-L690 Querious Skyhook FINAL Diplomatie Rapide
```

## Requirements

- Python 3.x
- No external dependencies required
