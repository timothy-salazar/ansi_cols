from collections.abc import Sequence, MutableSequence
from str_fmt_utils import default_format, underline, format_title_line

class ColCell():
    def __init__(
            self,
            contents,
            lpad=0,
            rpad=0,
            formatter=default_format
        ):
        self.contents = contents
        self.lpad = lpad
        self.rpad = rpad
        self.formatter = formatter

    def __len__(self):
        return self.lpad + len(self.contents) + self.rpad

    def __str__(self):
        return self.lpad*' ' + self.formatter(self.contents) + self.rpad*' '

    def __repr__(self):
        return self.lpad*' ' + self.formatter(self.contents) + self.rpad*' '

class Column(MutableSequence):
    def __init__(
            self,
            contents=None,
            lpad: int=2,
            rpad: int=0,
            formatter=default_format,
            header: str|None=None,
            header_lpad: int=2,
            header_formatter=underline,
        ):
        self.lpad = lpad
        self.rpad = rpad
        self.formatter = formatter
        self.header = header
        self.header_lpad = header_lpad
        self.header_formatter = header_formatter
        if contents:
            self.vals = [
                ColCell(i, self.lpad, self.rpad, self.formatter) 
                for i in contents]
        else:
            self.vals = []
        self.fmt = FormatCol(self)

    def __len__(self):
        """get number of items in column"""
        return len(self.vals)
    
    def __getitem__(self, index):
        return self.vals[index]

    def __setitem__(self, index, value):
        self.vals[index] = ColCell(
            value,
            self.lpad,
            self.rpad,
            self.formatter
        ) 

    def __delitem__(self, index):
        del self.vals[index]
    
    def insert(self, index, value):
        self.vals.insert(
                index, 
                ColCell(
                    value,
                    self.lpad,
                    self.rpad,
                    self.formatter
                ) 
            )
    
class FormatCol(Sequence):
    """ Input:
            col: Column - the parent column.
    """
    def __init__(
            self,
            parent
        ):
        self.parent = parent
    
    @property
    def header(self):

        return ColCell(
                self.parent.header,
                lpad = self.parent.header_lpad,
                formatter = self.parent.header_formatter
            ) 
        

    def __len__(self):
        return len([self.header] + self.parent.vals)
    
    def __getitem__(self, index):
        return ([self.header] + self.parent.vals)[index]

    @property
    def size(self):
        """ returns a tuple describing the size of the column as printed.
        """
        return len(self), self.width

    @property
    def width(self):
        """ width of the column
        """
        return max([len(i) for i in ([self.header] + self.parent.vals)])
    
class MultiCol(MutableSequence):
    def __init__(
            self,
            data=None,
            lpad: int=2,
            rpad: int=0,
            formatter=default_format,
            headers: list|None=None,
            headers_lpad: list|int=2,
            headers_formatter: list=underline,
            title: str=None,
            title_fmt=format_title_line,
            title_lpad: int=2,
            # frame=None

        ):
        self.lpad = lpad
        self.rpad = rpad
        self.formatter = formatter
        # self.headers = headers
        # self.header_lpad = header_lpad
        # self.header_formatter = header_formatter
        self.title = title
        self.title_fmt = title_fmt
        self.title_lpad = title_lpad

        self.cols = []
        if data:
            if isinstance(data, dict):
                self.__from_dict__(data)
            elif isinstance(data, Sequence):
                self.__from_list__(data)
            else:
                raise TypeError('"data" must be either a sequence or a dict')
        elif headers:
            self.__from_headers__(headers)

        if headers:
            self.set_headers(headers, headers_lpad, headers_formatter)

    def set_headers(self, headers, headers_lpad, headers_formatter):
        for v, col in enumerate(self.cols):
            if headers:
                col.header = headers[v]
            if isinstance(headers_lpad, Sequence):
                col.header_lpad = headers_lpad[v]
            else:
                col.header_lpad = headers_lpad
            if isinstance(headers_formatter, Sequence):
                col.header_formatter = headers_formatter[v]
            else:
                col.header_formatter = headers_formatter

    def __from_headers__(self, headers):
        for i in headers:
            self.cols.append(
                Column(
                    None,
                    lpad=self.lpad,
                    rpad=self.rpad,
                    formatter=self.formatter,
                ) 
            )

    def __from_list__(self, data):
        first_item = data.pop(0)
        for i in first_item:
            self.cols.append(
                Column(
                    i,
                    lpad=self.lpad,
                    rpad=self.rpad,
                    formatter=self.formatter,
                ) 
            )
        self += data

    def __from_dict__(self, data):
        for key, value in data.items():
            self.cols.append(
                Column(
                        value,
                        lpad=self.lpad,
                        rpad=self.rpad,
                        formatter=self.formatter,
                        header=key,
                ) 
            )

    def __len__(self):
        if len(self.cols) < 1:
            return 0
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
        if len(self.cols) != len(value_list):
            raise ValueError(f'''Length of values must match number of
                             columns! Expected {len(self.cols)}, received
                             {len(value_list)}''')
        for col, item in zip(self.cols, value_list):
            col.insert(index, item)

class BoxFrame(Sequence):
    def __init__(
            self,
            inner,
            lpad,
            rpad,
            top_pad,
            bot_pad
        ):
        self.inner = inner
        
        self.lpad = lpad
        self.rpad = rpad
        self.top_pad = top_pad
        self.bot_pad = bot_pad
        
        self.adj_left = self.lpad + 1
        self.adj_right = self.rpad + 1
        self.adj_top = self.top_pad + 1
        self.adj_bot = self.bot_pad + 1

        self.selected = False

    def __len__(self):
        """ The number of lines in the contents.
        The box frame adds two lines: the top and bottom of the box.
        """
        return 2 + len(self.inner)

    def __getitem__(self, index):
        return 

    @property
    def size(self):
        """ Returns the size of the box and its contents when printed to the
        terminal
        """
        inner_width, inner_height = self.inner.size
        width = inner_width + self.adj_left + self.adj_right
        height = inner_height + self.adj_top + self.adj_bot
        return width, height

    def selected(self):
        self.selected = not self.selected
    
