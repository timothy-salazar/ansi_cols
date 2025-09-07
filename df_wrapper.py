""" Wrapper for displaying dataframe in terminal
"""
from collections.abc import Sequence
from cell import MultiCol

# class DataFrameTermWrapper():
#     """ Wrapper for data frame
#     """
#     def __init__(
#             self,
#             df,
#             groupby_col,
#             groupby_as_first_col_name=True,
#             display_cols=None,
#             usecols=None,
#         ):
#         self.df = df
#         if usecols:
#             self.df = self.df[usecols]

#         if display_cols:
#             self.display_cols = display_cols
#         else:
#             self.display_cols = list(self.df.columns)
#             self.display_cols.pop(groupby_col)

#         if not groupby_as_first_col_name:
#             raise ValueError("That's not implemented yet")

#         self.sections = []
#         for title, lines in df.groupby(groupby_col, sort=False):
#             m = MultiCol(name=title,)
class DataFrameTermWrapper(Sequence):
    """ Wrapper for data frame
    """
    def __init__(
            self,
            df,
            groupby_col,
            display_cols=None,
            usecols=None,
            columns=2
        ):
        self.df = df
        self.sections = []
        for title, lines in df.groupby(groupby_col, sort=False):
            m = MultiCol(lines.values, title = title)
            m.headers = lines.columns
            self.sections.append(m)
        
        col_widths = None
        for sect in self.sections:
            if not col_widths:
                col_widths = [[col.width] for col in sect.cols]
                continue
            for v, col in enumerate(sect.cols):
                col_widths[v].append(col.width)
        
        col_widths = [max(i) for i in col_widths]
        for sect in self.sections:
            for col, width in zip(sect.cols, col_widths):
                col.override_width = width
    
    @property
    def width(self):
        
        return max([i.width for i in self.sections])
    
    def __getitem__(self, index):
        pass
    
    def __len__(self):
        pass

