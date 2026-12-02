INITIALS_STYLES = ("single", "multiple")
DEFAULT_INITIALS_STYLE = "multiple"


def resolve_initials_style(value: object) -> str:
    """
    Single place where the initials style is decided.

    Returns "single" or "multiple". A missing, empty or unknown value
    (for example when the setting is not sent by PURR) gives the default.
    """
    if isinstance(value, str):
        style = value.strip().lower()
        if style in INITIALS_STYLES:
            return style
    return DEFAULT_INITIALS_STYLE


def extract_initials(name: str, keep_compound_hyphen: bool = True, separator: str = ".") -> str:
    """
    Extracts initials from a name string, taking into account:
      - Second names and patronyms (space-separated parts)
      - Compound names (hyphen-separated parts)
      - Consonant digraphs/sounds (e.g., 'Ch', 'Ll', 'Sch'), if any are defined

    Parameters:
      - name: The string containing the name(s).
      - keep_compound_hyphen: If True, preserves hyphens in compound initials (e.g., J.-L.).
      - separator: The character placed after each initial (default is '.').
    """
    if not name or not isinstance(name, str):
        return ""

    # Digraphs/consonant clusters that count as one initial (lowercase).
    # Empty on purpose: with e.g. "th", "Thomas" would become "Th." instead of "T.".
    digraphs: set[str] = set()

    # Clean up extra whitespace
    name_clean = name.strip()

    # Split by whitespace to process each distinct name block (first name, second name, patronym)
    name_parts = name_clean.split()
    all_initials = []

    for part in name_parts:
        # Handle compound names connected by hyphens (e.g., "Jean-Luc", "Mary-Ann")
        subparts = part.split("-")
        part_initials = []

        for sub in subparts:
            sub_lower = sub.lower()
            matched_digraph = False

            # Check if the subpart starts with a known digraph (sorted by length descending for safety)
            for dg in sorted(digraphs, key=len, reverse=True):
                if sub_lower.startswith(dg):
                    # Capitalize the digraph properly (e.g., "Ch" or "Ll")
                    part_initials.append(sub[:len(dg)].capitalize())
                    matched_digraph = True
                    break

            # If no digraph matches, take the standard first letter
            if not matched_digraph and sub:
                part_initials.append(sub[0].upper())

        # Combine compound subpart initials with a hyphen or keep them flat
        if keep_compound_hyphen and len(part_initials) > 1:
            all_initials.append(f"{separator}-".join(part_initials))
        else:
            all_initials.extend(part_initials)

    # Join with the chosen separator and append a trailing separator if needed
    joined = separator.join(all_initials)
    return joined + (separator if all_initials and not joined.endswith(separator) else "")
