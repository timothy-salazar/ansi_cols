from collections.abc import Sequence
from str_fmt_utils import default_format

def FormatCol(Sequence):
    def __init__(
                self,
                col
            ):
        self.col = col
        

    def get_line(self, index, lpad, rpad):
        """ Input:
                index: index of the item (title is 0)
                lpad: amount of whitespace to pad on the left
                rpad: how much whitespace to pad on the right

        Returns the line at index "index", with the specified padding, and with
        additional padding so that when the line is printed it will be the
        same length as every other line in this column
        """
        x_fmtted = self.fmt_vals[index]
        # The length of the formatted value, including lpad and rpad
        x_len = lpad + self.display_widths[index] + rpad
        extra_padding = self.width - x_len
        line = ' ' * lpad + x_fmtted + ' ' * rpad + ' ' * extra_padding
        return line
    
    def __len__(self):
        """returns length of column"""
        return len(self.fmt_vals)

    def __getitem__(self, index):
        """returns item at index 'index', formatted so it will print as part
        of a column of uniform width
        """
        lpad = self.title_lpad if index == 0 else self.lpad
        return self.get_line(index, lpad, self.rpad)

    def __setitem__(self, index, value):
        pass

    def __delitem__(self, index):
        pass

    def insert(self, index, value):
        pass
