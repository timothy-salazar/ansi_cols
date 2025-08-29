"""class for a group of columns"""
from collections.abc import Sequence, MutableSequence
from col import Column
from str_fmt_utils import default_format, format_title_line


class MultiCol(MutableSequence):
    """ multiple columns grouped together
    
    Input:
        name: str - the name of the column
        extra_cols*: str - the names of additional columns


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
        """ Inserts the values at the given index.
            Input:
                index: int - the index where we want to insert values
                value_list: list or tuple - contains one item to be inserted into
                    each column
        """
        if len(self.cols) != len(value_list):
            raise ValueError(f'''Length of values must match number of
                             columns! Expected {len(self.cols)}, received
                             {len(value_list)}''')
        for col, item in zip(self.cols, value_list):
            col.insert(index, item)
        self.fmt.update_width()

class FmtMultiCol(Sequence):
    """ A class that acts as an attribute of a MultiCol. It separates out the
    "get text that we can print in the terminal" functionality, which just
    makes things a bit neater
    """
    def __init__(
                self,
                parent,
                box,
                title=None
            ):
        self.parent = parent
        self.box = box
        self.width = 0
        self.title = title
        self.adj = 0
        self.pre_rows = []
        if self.title:
            self.adj += 1
            self.pre_rows.append(title)
        if self.box:
            self.adj += 2
        self.update_width()

    # @property
    # def size(self):
    #     """ returns a tuple describing the size of the column as printed.
    #     """
    #     rows = len(self.fmt_vals)
    #     return rows, self.width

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
        "returns number of rows that will be printed to terminal"
        return len(self.parent.cols[0].fmt) + self.adj


    def __getitem2__(self, index):
        v = '│'
        if not self.box:
            return ''.join([col.fmt[index] for col in self.parent.cols])
        ()[index]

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
        """ calculates the width of the columns when printed in the terminal
        and updates the "width" attribute
        """
        self.width = sum([col.fmt.width for col in self.parent.cols])
        if self.box:
            self.width += 2

    def get_top(self):
        """ returns the top of a box that will fit around the columns
        """
        tl = '┌'
        tr = '┐'
        h = '─'
        return tl + h*(self.width - 2) + tr

    def get_bot(self):
        """ returns the bottom of a box that will fit around the columns
        """
        bl = '└'
        br = '┘'
        h = '─'
        return bl + h*(self.width - 2) + br
