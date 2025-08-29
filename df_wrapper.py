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
            usecols=None,
        ):
        if usecols:
            m = MultiCol(usecols)
        else:
            m = MultiCol(df.columns)
        
        [for title, lines in df.groupby(groupby_col, sort=False)]
