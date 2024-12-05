"""class for holding the formatted rows for the Column class"""
from collections.abc import MutableSequence
# from functools import cache

class FormatCol(MutableSequence):
    """ Input:
            col: Column - the parent column.

    """
    def __init__(
                self,
                col
            ):
        self.col = col
        self.fmt_vals = []
        self.display_widths = []
        self.width = 0
        # handle the header
        self.set_header()

    def set_header(self):
        """adds the formatted column name ot the fmt_vals and display_widths
        lists"""
        if self.col.header:
            header, header_fmt_len = self.fmt_val(
                    self.col.name,
                    self.col.header_fmt,
                    self.col.title_lpad
                )
            self.fmt_vals.append(header)
            self.display_widths.append(header_fmt_len)

    @property
    def size(self):
        """ returns a tuple describing the size of the column as printed.
        """
        rows = len(self.fmt_vals)
        return rows, self.width

    @property
    def inxp(self):
        """index plus: how much we should add to the index.
        Because we include the header as the first item in the list (if
        the "header" property of the parent column is True), we need to
        adjust the index when accessing items.
        """
        return 1 if self.col.header else 0

    def get_width(self):
        """ calculates  the width of the column when printed
        """
        max_display = max(self.display_widths) if self.display_widths else 0
        return self.col.lpad + max_display + self.col.rpad

    def add(self, x):
        """ Input:
                x: the item we want to add to this col

        Formats x and adds it to fmt_vals.
        Adds the width of the line (as printed) to display_widths
        """
        fmt_x, fmt_x_len = self.fmt_val(x, self.col.fmt)
        self.fmt_vals.append(fmt_x)
        self.display_widths.append(fmt_x_len)

    def __len__(self):
        """returns length of column in rows"""
        return len(self.fmt_vals)

    def __getitem__(self, index):
        """ Input:
                index: index of the item

        Returns the line at index "index", with the specified padding, and with
        additional padding so that when the line is printed it will be the
        same length as every other line in this column
        """
        if (index == 0) and self.col.header:
            lpad = self.col.title_lpad
        else:
            lpad = self.col.lpad

        x_fmtted = self.fmt_vals[index]
        # The length of the formatted value, including lpad and rpad
        # x_len = lpad + self.display_widths[index] + rpad
        # extra_padding = self.width - x_len
        # line = ' ' * lpad + x_fmtted + ' ' * rpad + ' ' * extra_padding
        line = ' ' * lpad + x_fmtted
        line = line.ljust(self.width)
        return line

    def __setitem__(self, index, value):
        fmt_x, fmt_x_len = self.fmt_val(value, self.col.fmt)
        self.fmt_vals[index] = fmt_x
        self.display_widths[index] = fmt_x_len
        self.width = self.get_width()


    def __delitem__(self, index):
        """ Removes the item at the given index from fmt_vals and
        display_widths, updating the "width" property 
        """
        del self.fmt_vals[index + self.inxp]
        del self.display_widths[index + self.inxp]
        self.width = self.get_width()

    def insert(self, index, value):
        fmt_x, fmt_x_len = self.fmt_val(value, self.col.fmt)
        self.fmt_vals.insert(index + self.inxp, fmt_x)
        self.display_widths.insert(index + self.inxp, fmt_x_len)
        self.width = self.get_width()

    def fmt_val(
                self,
                x,
                fmt_func,
                lpad = None,
                rpad = None
            ):
        """ Input:
                x: value we want to format
                fmt_func: function - the function we'll apply to x
            Output:
                fmt_x: str - the formatted version of x
                fmt_x_width: int - the display length of fmt_x

        This also updates the self.width attribute if the display length of
        fmt_x is greater than self.width
        """
        lpad = lpad if lpad else self.col.lpad
        rpad = rpad if rpad else self.col.rpad
        print('lpad', lpad)
        print('rpad', rpad)
        result = fmt_func(x)
        if isinstance(result, str):
            fmt_x = result
            fmt_x_len = len(result)
        elif len(result) == 2:
            fmt_x, fmt_x_len = result
            assert isinstance(fmt_x, str)
            assert isinstance(fmt_x_len, int)
        else:
            raise ValueError(
                '''The fmt() and header_fmt() function provided to ServerCol
                class should return a string, otherwise it should return a
                string and an integer representing the display length of that
                string'''
            )
        # # gets the printed width of the row (including padding) and updates
        # # self.width if necessary
        # row_width = lpad + fmt_x_len + rpad
        # if row_width > self.width:
        #     self.width = row_width
        return fmt_x, fmt_x_len

    def get_line(self, index, lpad):
        """ Input:
                index: index of the item (title is 0)
                lpad: amount of whitespace to pad on the left

        Returns the line at index "index", with the specified padding, and with
        additional padding so that when the line is printed it will be the
        same length as every other line in this column
        """
        x_fmtted = self.fmt_vals[index]
        # The length of the formatted value, including lpad and rpad
        # x_len = lpad + self.display_widths[index] + rpad
        # extra_padding = self.width - x_len
        # line = ' ' * lpad + x_fmtted + ' ' * rpad + ' ' * extra_padding
        line = ' ' * lpad + x_fmtted
        line = line.ljust(self.width)
        return line
