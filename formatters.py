from str_fmt_utils import make_color

class DefaultFormatter():
    def __init__(self):
        self.adj = 0

    def __call__(self, text):
        return str(text)

class DefaultSelector():
    def __init__(self):
        self.adj = 0
    
    def __call__(self, text):
        return f'\033[48:5:236;1m{text}\033[0m'

class UnderlineFormatter():
    def __init__(self):
        self.adj = 0

    def __call__(self, text):
        return f'\033[4m{text!s}\033[0m'
 
class TitleFormatter():
    def __init__(
            self,
            color_pad: int=1
        ):
        self.color_pad = color_pad
        self.adj = 2*color_pad

    def __call__(self, text):
        padding = self.color_pad * ' '
        text = padding + text + padding
        fmt_text = make_color(text, 32) # 32 is green, 92 is lime green
        fmt_text = make_color(fmt_text, 7) # Inverts colors
        return fmt_text
