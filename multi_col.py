"""class for server group"""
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
        self.width = 0
        self.header = header

        # We initialize self.cols with the column that will hold server names
        self.cols = []
        server_col = Column(
            self.name,
            lpad = default_lpad,
            rpad=default_rpad,
            formatter=default_fmt,
            title_lpad = name_lpad,
            header_formatter = name_fmt,
            header = header,
        )
        self.cols.append(server_col)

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

    @property
    def col_dict(self):
        """ returns a dictionary mapping column names to columns
        """
        return {col.name:col for col in self.cols}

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

    def __delitem__(self, index):
        for col in self.cols:
            del col[index]

    def insert(self, index, value_list):
        """ Inserts the value at the given index
        """
        if len(self.cols) != len(value_list):
            raise ValueError(f'''Length of values must match number of
                             columns! Expected {len(self.cols)}, received
                             {len(value_list)}''')
        for col, value in zip(self.cols, value_list):
            col.insert(index, value)

class FmtMultiCol(Sequence):
    """ does stuff and things
    """
    def __init__(
                self,
                parent,
                box
            ):
        self.parent = parent
        self.box = box

    def __len__(self):
        "returns number of rows"
        if self.box:
            return len(self.parent.cols[0]) + 2
        else:
            return len(self.parent.cols[0])

    def __getitem__(self, index):
        return ''.join([col.fmt[index] for col in self.parent.cols])
