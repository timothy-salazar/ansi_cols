"""class for a column"""
from collections.abc import MutableSequence
from str_fmt_utils import default_format
from fmt_col import FormatCol

class Column(MutableSequence):
    """column class
    
    Input:
        name: str - the name of the column
        lpad: int - how much padding should be applied to the left side
            of each row.
        rpad: int - how much padding should be applied to the right side
            of each row.
        fmt: function - a function that returns a string. It will be applied
            to each value that is added to the column with add(). 
                > fmt('some text')
                >> SOME TEXT!
            In order to handle ANSI escape characters which will cause a
            mismatch between the length of the string and the length of the
            string when printed, fmt() can optionally return an integer
            representing the width of the string AS DISPLAYED!
            In the example below, fmt() makes the text red with ANSI escape
            characters, for example. It returns a 19 character long string
            that is 10 characters long when printed in the terminal:
                > fmt('some text')
                >> ('\x1b[91mSOME TEXT!\x1b[0m', 10)
        header_fmt: function - same as above, but applied to "name" to create
            the "print_name" attribute.
    Attributes:
        self.rows: list - contains the raw values added to the column with
            the add() method
        self.print_rows: list of strings - contains the values added to the
            column with the add() method, BUT:

                - if fmt was provided, they have been formatted
    """
    def __init__(
                self,
                name: str,
                lpad: int=2,
                rpad: int=0,
                formatter=default_format,
                title_lpad=2,
                header_formatter=default_format,
                header=True,
            ):
        # informational attributes
        self.name = name
        self.width = 0
        # formatting attributes
        self.lpad = lpad
        self.rpad = rpad
        # format functions
        self.formatter = formatter
        self.header_formatter = header_formatter
        # stores the rows/row info
        self.vals = []
        # self.fmt_vals = []
        # self.display_widths = []
        # format the name to get a header
        self.title_lpad = title_lpad
        self.header = header

        # FormatCol - this handles the formatting.
        # I broke it into a separate class for aesthetic reasons
        self.fmt = FormatCol(self)

        # self.vals.append(name)
        # header, header_fmt_len = self.fmt_val(
        #         name,
        #         header_fmt,
        #         title_lpad
        #     )
        # self.fmt_vals.append(header)
        # self.display_widths.append(header_fmt_len)
        # self.header = header

    @property
    def inxp(self):
        """index plus: how much we should add to the index.
        Because we include the header as the first item in the list (if
        the "header" property of the parent column is True), we need to
        adjust the index when accessing items.
        """
        return 1 if self.header else 0

    def __len__(self):
        """returns number of values in column"""
        return len(self.vals)

    def __getitem__(self, index):
        return self.vals[index]

    def __setitem__(self, index, value):
        self.vals[index] = value
        self.fmt[index + self.inxp] = value

    def __delitem__(self, index):
        del self.vals[index]
        del self.fmt[index + self.inxp]

    def insert(self, index, value):
        self.vals.insert(index, value)
        self.fmt.insert(index + self.inxp, value)

    # def add(self, x):
    #     """ Input:
    #             x: the item we want to add to this col
    #     Adds x to rows.
    #     Formats x and adds it to print_rows
    #     """
    #     self.vals.append(x)
        # fmt_x, fmt_x_len = self.fmt_val(x, self.fmt)
        # self.fmt_vals.append(fmt_x)
        # self.display_widths.append(fmt_x_len)

    # def get_line(self, index, lpad, rpad):
    #     """ Input:
    #             index: index of the item (title is 0)
    #             lpad: amount of whitespace to pad on the left
    #             rpad: how much whitespace to pad on the right

    #     Returns the line at index "index", with the specified padding, and with
    #     additional padding so that when the line is printed it will be the
    #     same length as every other line in this column
    #     """
    #     x_fmtted = self.fmt_vals[index]
    #     # The length of the formatted value, including lpad and rpad
    #     x_len = lpad + self.display_widths[index] + rpad
    #     extra_padding = self.width - x_len
    #     line = ' ' * lpad + x_fmtted + ' ' * rpad + ' ' * extra_padding
    #     return line

    # def __len__(self):
    #     """returns length of column"""
    #     return len(self.fmt_vals)

    # def __getitem__(self, index):
    #     """returns item at index 'index', formatted so it will print as part
    #     of a column of uniform width
    #     """
    #     lpad = self.title_lpad if index == 0 else self.lpad
    #     return self.get_line(index, lpad, self.rpad)


