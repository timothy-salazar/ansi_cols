from collections.abc import Sequence, MutableSequence
from formatters import DefaultFormatter, UnderlineFormatter, TitleFormatter
from functools import reduce

class ColCell():
    def __init__(
            self,
            parent,
            contents,
            lpad=0,
            rpad=0,
            formatter=DefaultFormatter
        ):
        self.parent = parent
        self.contents = contents
        self.lpad = lpad
        self.rpad = rpad
        self.formatter = formatter()

    def __len__(self):
        return len(self.contents) + self.extra_spaces

    def __str__(self):
        just_width = self.parent.width - self.extra_spaces
        extra_rpad = just_width - len(self.contents)
        fmt_text = self.formatter(self.contents) 
        return self.lpad*' ' + fmt_text + self.rpad*' ' + ' '*extra_rpad

    def __repr__(self):
        return f'"{str(self)}"'

    @property
    def extra_spaces(self):
        return self.lpad + self.rpad + self.formatter.adj


class Column(MutableSequence):
    def __init__(
            self,
            contents=None,
            lpad: int=2,
            rpad: int=0,
            formatter=DefaultFormatter,
            header: str|None=None,
            header_lpad: int=2,
            header_formatter=UnderlineFormatter,
        ):
        self.lpad = lpad
        self.rpad = rpad
        self.formatter = formatter
        self.header = header
        self.header_lpad = header_lpad
        self.header_formatter = header_formatter
        self.vals = []
        for i in contents:
            self.vals.append(
                ColCell(
                    parent = self, 
                    contents = i,
                    lpad = self.lpad,
                    rpad = self.rpad,
                    formatter = self.formatter
                ) 
            )
        self.fmt = FormatCol(self)

    def __len__(self):
        """get number of items in column"""
        return len(self.vals)
    
    def __getitem__(self, index):
        return self.vals[index]

    def __setitem__(self, index, value):
        self.vals[index] = ColCell(
            parent = self,
            contents = value,
            lpad = self.lpad,
            rpad = self.rpad,
            formatter = self.formatter
        ) 

    def __delitem__(self, index):
        del self.vals[index]
    
    def insert(self, index, value):
        self.vals.insert(
                index, 
                ColCell(
                    parent = self,
                    contents = value,
                    lpad = self.lpad,
                    rpad = self.rpad,
                    formatter = self.formatter
                ) 
            )
    
    @property
    def width(self):
        return self.fmt.width
    
    @property
    def height(self):
        return self.fmt.height

    @property
    def size(self):
        return self.fmt.size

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
        if not self.parent.header:
            return []
        return [
            ColCell(
                parent = self.parent,
                contents = self.parent.header,
                lpad = self.parent.header_lpad,
                formatter = self.parent.header_formatter
            )
        ]
        
    def __len__(self):
        return len(self.header + self.parent.vals)
    
    def __getitem__(self, index):
        item = (self.header + self.parent.vals)[index]
        return item

    @property
    def size(self):
        """ returns a tuple describing the size of the column as printed.
        """
        return len(self), self.width

    @property
    def width(self):
        """ width of the column as printed
        """
        return max([len(i) for i in (self.header + self.parent.vals)])

class MultiCol(MutableSequence):
    def __init__(
            self,
            data=None,
            lpad: int=2,
            rpad: int=0,
            formatter=DefaultFormatter,
            headers: list|None=None,
            headers_lpad: list|int=2,
            headers_formatter: list=UnderlineFormatter,
            title: str=None,
            title_lpad: int=1,
            title_formatter=TitleFormatter,
        ):
        self.lpad = lpad
        self.rpad = rpad
        self.formatter = formatter
        self.title = title
        self.title_formatter = title_formatter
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
        self.fmt = MultiFormat(self)
        self.frame = BoxFrame(self, self.fmt)

    @property
    def width(self):
       if not self.cols:
           return 0
       return sum([col.width for col in self.cols])

    @property
    def height(self):
        if not self.cols:
            return 0
        return self.cols[0].height

    @property
    def size(self):
        return self.width, self.height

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

class MultiFormat(Sequence):
    def __init__(
            self,
            parent
        ):
        self.parent = parent
    
    # @property
    # def title(self):
    #     if not self.parent.title:
    #         return None
    #     return ColCell(
    #             parent = self.parent,
    #             contents = self.parent.title,
    #             lpad = self.parent.title_lpad,
    #             formatter = self.parent.title_formatter
    #         )

    def __len__(self):
        return len(self.parent)
    
    def __getitem__(self, index):
        # if not self.title:
        #     pass
        # elif index == 0:
        #     return str(self.title)
        # else:
        #     index = index - 1

        summify = lambda x,y: str(x) + str(y)
        fmt_row = [col.fmt[index] for col in self.parent.cols]
        return reduce(summify, fmt_row, '')
    
        # fmt_cols = [col.fmt for col in self.parent.cols]
        # line_tuples = [i for i in zip(*fmt_cols)]
        # if self.title:
        #     line_tuples = [[self.title]] + line_tuples
        # lines = [reduce(summify, i, '') for i in line_tuples]
        # return (lines)[index]

class BoxFrame(Sequence):
    def __init__(
            self,
            parent,
            inner,
            lpad=0,
            rpad=0,
            top_pad=0,
            bot_pad=0
        ):
        self.parent = parent
        self.inner = inner
        
        self.lpad = lpad
        self.rpad = rpad
        self.top_pad = top_pad
        self.bot_pad = bot_pad
        
        self.adj_left = self.lpad + 1
        self.adj_right = self.rpad + 1
        self.adj_top = self.top_pad + 1
        self.adj_bot = self.bot_pad + 1

        self.tl = '┌'
        self.tr = '┐'
        self.bl = '└'
        self.br = '┘'
        self.h = '─'
        self.v = '│'

        self.selected = False

    def __len__(self):
        """ The number of lines in the contents.
        The box frame adds two lines: the top and bottom of the box.
        """
        return 2 + len(self.inner)

    def __getitem__(self, index):
        bordered = [self.v + i + self.v for i in self.inner]
        lines = [self.top] + bordered + [self.bottom]
        if self.title:
            lines = [self.title] + lines
        return lines[index]

    @property
    def title(self):
        if not self.parent.title:
            return None
        return ColCell(
                parent = self.parent,
                contents = self.parent.title,
                lpad = self.parent.title_lpad,
                formatter = self.parent.title_formatter
            )

    @property
    def bottom(self):
        return self.bl + self.h*self.parent.width + self.br
    
    @property
    def top(self):
        return self.tl + self.h*self.parent.width + self.tr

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
