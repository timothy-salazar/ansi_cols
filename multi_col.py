"""class for server group"""
from collections.abc import Sequence
from col import Column
from str_fmt_utils import default_format, format_title_line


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
        server_col = Column(
            self.name,
            lpad = default_lpad,
            rpad=default_rpad,
            fmt=default_fmt,
            title_lpad = name_lpad,
            header_fmt = name_fmt
        )
        self.cols.append(server_col)

        other_cols = [
            Column(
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
