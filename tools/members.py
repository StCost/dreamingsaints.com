"""Per-member page data for build_pages.py. A member missing from these tables still gets a page:
the default theme, and the roles as the description."""
MEMBER_THEME = {"stcost": "t-vapor", "sttaya": "t-cozy", "stgrikus": "t-neon"}
DEFAULT_THEME = "t-vapor"

BIO = {   # one line each, used as the search and share description
    "stcost": "Team lead and programmer of COLLAPSE MACHINE, Ball-Aqua and Whomers Ate My Lawn!",
    "sttaya": "Makes the 3D art, animation and levels. Built the first 3D models for RISING BONEvR.",
    "stgrikus": "Technical sound designer. Plays guitar since 2012 and studies how sound works in games.",
}


def theme_of(pid):
    return MEMBER_THEME.get(pid, DEFAULT_THEME)


def description_of(person, pid):
    """The one-line description: the bio, else the person's roles, else just their name's team."""
    bio = BIO.get(pid)
    if bio:
        return f'{person["name"]}: {bio}'
    roles = ", ".join(person.get("roles") or [])
    return f'{person["name"]}: {roles}.' if roles else f'{person["name"]}.'
