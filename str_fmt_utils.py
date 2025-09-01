"""utility functions"""

def default_format(x):
    """ Returns x cast as a string
    """
    return str(x)

def boxify(
        lines: list,
        width: int,
        title: str|None=None):
    """ Input:
            lines: list of strings - the lines that the user wants to surround
                in a box
            width: int - the width of the lines contained in "lines" (not the
                width of the lines returned by this function, since it doesn't
                include the '│' characters on left and right)
            title: str (optional) - the title line to include above the rest
                of the info
        Output:
            boxed_lines: list of strings - the lines in "lines", along with a
                new line from "title", surrounded by box characters so they
                can be printed on the terminal.
    """
    tl = '┌'
    tr = '┐'
    bl = '└'
    br = '┘'
    h = '─'
    v = '│'

    top = tl + h*width + tr
    bottom = bl + h*width + br
    boxed_lines = [top]
    if title:
        lines = [title] + lines
    for line in lines:
        boxed_lines.append(v + line + v)
    boxed_lines.append(bottom)
    return boxed_lines

def make_color(text, color):
    '''makes the text colored using ANSI escape characters
    https://en.wikipedia.org/wiki/ANSI_escape_code#Colors
    '''
    return f'\033[{color}m{text!s}\033[0m'

def underline(text):
    '''makes the text colored using ANSI escape characters
    https://en.wikipedia.org/wiki/ANSI_escape_code#Colors
    '''
    return f'\033[4m{text!s}\033[0m'

def format_title_line(title: str,
                      color_pad: int=1):
    """ Input:
            title: str - the title of a group of columns
            color_pad: int - how many spaces to the left and right of the 
                title text should be formatted in the same way as the title 
                text (green background)?
            lpad: int - how many unformatted spaces should be added to the left
                side of the line?
        Output:
            fmt_title: str - the title given, capitalized with black text on a
                green background. The green background extends "color_pad"
                spaces ot the left and right.
            display_len: int - the length of the "fmt_title" string when it's
                printed to the terminal. This will be less than len(fmt_title),
                since fmt_title includes a bunch of ANSI escape characters to
                set foreground/background colors.
    """
    title = ' '*color_pad + title + ' '*color_pad
    title = title.upper()
    display_len = len(title)
    fmt_title = make_color(title, 32) # 32 is green, 92 is lime green
    fmt_title = make_color(fmt_title, 7) # Inverts colors
    return fmt_title, display_len
