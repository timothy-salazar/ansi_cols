"""class for server group"""
from collections.abc import Sequence
from col import ServerCol

def default_format(x):
    """ Returns x cast as a string
    """
    return str(x)

def boxify(
        lines: list,
        width: int,
        title: str=None):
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
    '''makes the text colored using ANSI escape characters'''
    return f'\033[{color}m{text!s}\033[0m'

def format_title_line(title: str,
                      color_pad: int=1):
    """ Input:
            title: str - the title of a block of EC2 instances (probably the
                account name)
            color_pad: int - how many spaces to the left and right of the 
                title text should be formatted in the same way as the title 
                text (green background)?
            lpad: int - how many unformatted spaces should be added to the left
                side of the line?
        Output:
            returns a string of length "width" containing the capitalized title 
            as black text on a green background, with the green background 
            extending "color_pad" spaces to the left and right, and with "lpad"
            unformatted spaces on the left side. 
    """
    title = ' '*color_pad + title + ' '*color_pad
    title = title.upper()
    display_len = len(title)
    title = make_color(title, 32) # 32 is green, 92 is lime green
    title = make_color(title, 7) # Inverts colors
    return title, display_len

class MultiCol(Sequence):
    """a multiple columns grouped together"""
    def __init__(
                self,
                name,
                *extra_cols,
                name_fmt=format_title_line,
                name_lpad: int=1,
                default_lpad=2,
                default_rpad=0,
                default_fmt=default_format,
                default_title_lpad: int=2,
                default_header_fmt=default_format,
            ):
        self.name = name
        self.name_fmt = name_fmt
        self.width = 0

        # We initialize self.cols with the column that will hold server names
        self.cols = []
        server_col = ServerCol(
            self.name,
            lpad = default_lpad,
            rpad=default_rpad,
            fmt=default_fmt,
            title_lpad = name_lpad,
            header_fmt = name_fmt
        )
        self.cols.append(server_col)

        other_cols = [
            ServerCol(
                col_name,
                lpad = default_lpad,
                rpad = default_rpad,
                fmt = default_fmt,
                title_lpad = default_title_lpad,
                header_fmt = default_header_fmt
            ) for col_name in extra_cols]
        self.cols += other_cols

    def __len__(self):
        "returns number of rows"
        return len(self.cols[0])

    def __getitem__(self, index):
        """returns a display line. If these are all printed, it should
        result in one or more columns
        """
        return ''.join([col[index] for col in self.cols])
