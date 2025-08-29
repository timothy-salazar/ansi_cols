""" Wrapper for displaying dataframe in terminal
"""
from multi_col import MultiCol

class DataFrameTermWrapper():
    """ Wrapper for data frame
    """
    def __init__(
            self,
            df,
            groupby_col,
            groupby_as_first_col_name=True,
            display_cols=None,
            usecols=None,
        ):
        self.df = df
        if usecols:
            self.df = self.df[usecols]

        if display_cols:
            self.display_cols = display_cols
        else:
            self.display_cols = list(self.df.columns)
            self.display_cols.pop(groupby_col)

        if not groupby_as_first_col_name:
            raise ValueError("That's not implemented yet")

        self.sections = []
        for title, lines in df.groupby(groupby_col, sort=False):
            m = MultiCol(name=title,)
