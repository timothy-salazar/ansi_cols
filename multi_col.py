"""class for a group of columns"""
from collections.abc import Sequence, MutableSequence
from col import Column
from str_fmt_utils import default_format, format_title_line


class MultiCol(MutableSequence):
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
                header=True,
                box=True
            ):
        self.name = name
        self.name_fmt = name_fmt
        self.header = header

        # The first column. We break it out because I want it to be easy to
        # format this differently from the other columns.
        self.cols = []
        first_col = Column(
            self.name,
            lpad = default_lpad,
            rpad=default_rpad,
            formatter=default_fmt,
            title_lpad = name_lpad,
            header_formatter = name_fmt,
            header = header,
        )
        self.cols.append(first_col)

        # the rest of the columns
        other_cols = [
            Column(
                col_name,
                lpad = default_lpad,
                rpad = default_rpad,
                formatter = default_fmt,
                title_lpad = default_title_lpad,
                header_formatter = default_header_fmt,
                header = header,
            ) for col_name in extra_cols]
        self.cols += other_cols
        self.fmt = FmtMultiCol(self, box)

    def __len__(self):
        "returns number of rows"
        return len(self.cols[0])

    def __getitem__(self, index):
        return [col[index] for col in self.cols]

    def __setitem__(self, index, value_list):
        if len(self.cols) != len(value_list):
            raise ValueError(f'''Length of values must match number of
                             columns! Expected {len(self.cols)}, received
                             {len(value_list)}''')
        for col, value in zip(self.cols, value_list):
            col[index] = value
        self.fmt.update_width()

    def __delitem__(self, index):
        for col in self.cols:
            del col[index]
        self.fmt.update_width()

    def insert(self, index, value_list):
        """ Inserts the value at the given index
        """
        if len(self.cols) != len(value_list):
            raise ValueError(f'''Length of values must match number of
                             columns! Expected {len(self.cols)}, received
                             {len(value_list)}''')
        for col, value in zip(self.cols, value_list):
            col.insert(index, value)
        self.fmt.update_width()

class FmtMultiCol(Sequence):
    """ A class that acts as an attribute of a MultiCol. It separates out the
    "get text that we can print in the terminal" functionality, which just
    makes things a bit neater
    """
    def __init__(
                self,
                parent,
                box
            ):
        self.parent = parent
        self.box = box
        self.width = None
        self.update_width()

    def inxt(self, index):
        """index translate:
        If we're boxifying, this translates indices. 0 becomes -1 (which we
        check to know if we should draw the bottom of the box), and we
        translate negative indices to positive indices
        """
        if not self.box:
            return index
        if index >= 0:
            return index - 1
        if index < -self.width:
            raise IndexError
        return index % self.width

    def __len__(self):
        "returns number of rows"
        if self.box:
            return len(self.parent.cols[0]) + 2
        else:
            return len(self.parent.cols[0])

    def __getitem__(self, index):
        v = '│'
        if self.box:
            index = self.inxt(index)
            if index == -1:
                return self.get_top()
            if index == (len(self) - 1):
                return self.get_bot()
            inside = ''.join([col.fmt[index] for col in self.parent.cols])
            return v + inside + v
        else:
            return ''.join([col.fmt[index] for col in self.parent.cols])

    def update_width(self):
        """ calculates the width of the columns when printed side by side
        """
        self.width = sum([col.fmt.width for col in self.parent.cols])

    def get_top(self):
        """ returns the top of a box that will fit around the columns
        """
        tl = '┌'
        tr = '┐'
        h = '─'
        return tl + h*self.width + tr

    def get_bot(self):
        """ returns the bottom of a box that will fit around the columns
        """
        bl = '└'
        br = '┘'
        h = '─'
        return bl + h*self.width + br
