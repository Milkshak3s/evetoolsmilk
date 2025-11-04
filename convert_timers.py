#!/usr/bin/env python3
"""
Convert EVE Online timer data from input format to organized output format.
"""

from datetime import datetime
import re


def parse_input_file(filename):
    """Parse the input file and extract timer entries."""
    with open(filename, 'r', encoding='utf-8') as f:
        raw_lines = f.readlines()

    # Strip line numbers (format: "   123→content")
    lines = []
    for line in raw_lines:
        if '→' in line:
            # Split on → and take everything after it
            content = line.split('→', 1)[1].rstrip('\n')
            lines.append(content)
        else:
            lines.append(line.rstrip('\n'))

    entries = []
    i = 0

    while i < len(lines):
        # Skip empty lines and whitespace-only lines
        line_content = lines[i].strip()
        if not line_content:
            i += 1
            continue

        # Start of a new entry - first line has date/time
        if re.match(r'\d{4}-\d{2}-\d{2}', line_content):
            entry = {}

            # Line 1: Date and time
            parts = lines[i].split('\t')
            if len(parts) >= 1:
                entry['datetime'] = parts[0].strip()

            # Line 2: Time remaining and system
            i += 1
            if i < len(lines):
                parts = lines[i].split('\t')
                if len(parts) >= 2:
                    entry['system'] = parts[1].strip()

            # Line 3: Could be planet or region
            i += 1
            if i < len(lines) and lines[i].strip():
                parts = lines[i].split('\t')
                content = parts[0].strip()

                # Check if this looks like a region (has "ly" distance)
                if 'ly' in lines[i]:
                    entry['region'] = content
                else:
                    # It's a planet/location
                    entry['planet'] = content
                    # Line 4: Region and distance
                    i += 1
                    if i < len(lines) and lines[i].strip():
                        parts = lines[i].split('\t')
                        entry['region'] = parts[0].strip()

            # Line N: Jumps (skip)
            i += 1

            # Line N+1: Empty line (skip)
            i += 1

            # Line N+2: Structure type
            i += 1
            if i < len(lines) and lines[i].strip():
                entry['structure'] = lines[i].strip()

            # Line N+3: Status (Armor/Hull/Final)
            i += 1
            if i < len(lines) and lines[i].strip():
                entry['status'] = lines[i].strip()

            # Line N+4: Standing (friendly/hostile)
            i += 1
            if i < len(lines) and lines[i].strip():
                entry['standing'] = lines[i].strip()

            # Next 1-2 lines: Additional info and/or owner
            # We need to look ahead to find the owner (if it exists)
            # Owner is typically the last non-empty, non-dash line before the next entry
            remaining_lines = []
            i += 1
            while i < len(lines):
                line = lines[i].strip()
                # Stop if we hit the start of next entry or multiple blank lines
                if re.match(r'\d{4}-\d{2}-\d{2}', line):
                    i -= 1  # Back up so we process this line next time
                    break
                if line and line != '-':
                    remaining_lines.append(line)
                    i += 1
                elif not line:
                    # Empty line - might be separator
                    # Check if next line is also empty or is start of new entry
                    if i + 1 < len(lines):
                        next_line = lines[i + 1].strip()
                        if not next_line or re.match(r'\d{4}-\d{2}-\d{2}', next_line):
                            break
                    i += 1
                else:
                    i += 1

            # Last non-empty line is usually the owner
            if remaining_lines:
                entry['owner'] = remaining_lines[-1]

            # Add entry if it has minimum required fields
            if 'datetime' in entry and 'system' in entry:
                entries.append(entry)

        i += 1

    return entries


def format_output(entries, reference_date=None):
    """Format entries into categorized output."""
    if not entries:
        return ""

    # Use the first entry's date as reference if not provided
    if reference_date is None and entries:
        try:
            dt = datetime.strptime(entries[0]['datetime'], '%Y-%m-%d %H:%M')
            reference_date = dt.strftime('%A %Y-%m-%d - %H:%M + 36hrs')
        except:
            reference_date = "Date Unknown"

    output_lines = []
    output_lines.append(reference_date)
    output_lines.append("")
    output_lines.append("Offensive Ops:")
    output_lines.append("")
    output_lines.append("")

    # Categorize entries
    defense_high_priority = []
    defense_other = []
    offensive = []

    for entry in entries:
        standing = entry.get('standing', '').lower()
        structure = entry.get('structure', '').lower()

        # Determine the actual status after conversion rules
        status = entry.get('status', '').upper()
        final_structures_for_conversion = ['skyhook', 'astrahus', 'raitaru', 'athanor', 'mercenary den']
        if any(struct in structure for struct in final_structures_for_conversion):
            if status in ['HULL', 'ARMOR']:
                status = 'FINAL'

        if standing == 'friendly':
            # Exclude skyhooks, mercenary dens, and metenox from high priority
            exclude_from_high_priority = ['skyhook', 'mercenary den', 'metenox']
            is_excluded = any(excluded in structure for excluded in exclude_from_high_priority)

            if status == 'FINAL' and not is_excluded:
                defense_high_priority.append(entry)
            else:
                defense_other.append(entry)
        elif standing == 'hostile':
            offensive.append(entry)

    # Defense Timer - High Priority
    output_lines.append("Defense Timer - High Priority:")
    if defense_high_priority:
        for entry in defense_high_priority:
            line = format_timer_line(entry, high_priority=True)
            output_lines.append(line)
    output_lines.append("")
    output_lines.append("")

    # Defensive Timer - Other
    output_lines.append("Defensive Timer - Other:")
    if defense_other:
        for entry in defense_other:
            line = format_timer_line(entry)
            output_lines.append(line)
    output_lines.append("")
    output_lines.append("")

    # Offensive Timer
    output_lines.append("Offensive Timer:")
    if offensive:
        for entry in offensive:
            line = format_timer_line(entry)
            output_lines.append(line)
    output_lines.append("")
    output_lines.append("")

    return '\n'.join(output_lines)


def format_timer_line(entry, high_priority=False):
    """Format a single timer entry into output format."""
    datetime_str = entry.get('datetime', '')
    system = entry.get('system', '')
    region = entry.get('region', '')
    structure = entry.get('structure', '')
    status = entry.get('status', '').upper()
    owner = entry.get('owner', '')

    # Simplify structure name
    structure_lower = structure.lower()
    if 'skyhook' in structure_lower:
        structure = 'Skyhook'
    elif 'astrahus' in structure_lower:
        structure = 'Astrahus'
    elif 'raitaru' in structure_lower:
        structure = 'Raitaru'
    elif 'athanor' in structure_lower:
        structure = 'Athanor'
    elif 'metenox' in structure_lower:
        structure = 'Metenox'
    elif 'mercenary den' in structure_lower:
        structure = 'Mercenary Den'

    # Translate hull/armor to FINAL for specific structure types
    final_structures = ['skyhook', 'astrahus', 'raitaru', 'athanor', 'mercenary den']
    if any(struct in structure_lower for struct in final_structures):
        if status in ['HULL', 'ARMOR']:
            status = 'FINAL'

    # Use ? if no owner is present
    if not owner:
        owner = '?'

    line = f"{datetime_str} {system} {region} {structure} {status} {owner}"

    if high_priority:
        line = f"!! {line} !!"

    return line


def main():
    """Main conversion function."""
    # Parse input
    entries = parse_input_file('input.txt')

    # Format output
    output = format_output(entries)

    # Write output
    with open('converted_output.txt', 'w', encoding='utf-8') as f:
        f.write(output)

    print(f"Converted {len(entries)} timer entries.")
    print("Output written to: converted_output.txt")


if __name__ == '__main__':
    main()
