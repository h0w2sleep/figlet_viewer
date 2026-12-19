from textual.app import App, ComposeResult
from textual.containers import Container
from textual.widgets import Static, Label, Input
from textual.binding import Binding
from textual.theme import Theme
from textual import on

import pyfiglet
import argparse
import random
import sys


class HelpMenu(Static):

    DEFAULT_CSS = '''
    HelpMenu {
        width: auto;
        height: auto;
        background: black;
        align-horizontal: center;
        align-vertical: middle;
        layer: two;
        border: round $primary;
    }
    '''

    help_menu = '''

    ESC : show/hide help menu    

    ->  : next font
    <-  : prev font

    r   : random font
    g   : go to number of font

    q   : exit
    '''

    def render(self) -> str:
        return self.help_menu

class FigletView(App):

    CSS = '''
    Screen {
        align: center middle;
        background: black;
        border: round $primary;
        layers: one two three;
    }

    #container {
        layout: horizontal;
        height: 1;
        dock: top;
        background: #2B303B;
    }

    #left-text {
        text-align: left;
        width: 25%;
    }

    #center-text {
        text-align: center;
        width: 50%;
    }

    #right-text {
        text-align: right;
        width: 25%;
    }

    #text {
        width: auto;
    }

    #font-input {
        width: 15%;
        height: auto;
        background: black;
        align-horizontal: center;
        align-vertical: middle;
        layer: theme;
        border: round $primary;
    }
    '''

    BINDINGS = [
        Binding(key='q', action='quit'),
        Binding(key='escape', action='show_help'),
        Binding(key='h', action='show_help'),
        Binding(key='right', action='next'),
        Binding(key='left', action='prev'),
        Binding(key='r', action='random_font'),
        Binding(key='g', action='show_font_input'),
    ]

    font_input_visible = False
    help_visible = False

    def __init__(self, text):
        super().__init__()
        self.text = text
        self.index = 0

        self.fonts = pyfiglet.FigletFont.getFonts()
        self.fonts.sort()

    def compose(self) -> ComposeResult:
        yield Container(
            Static(f' Font: {self.fonts[self.index]}', id='left-text'),
            Static('', id='center-text'),
            Static('ESC - help ', id='right-text'),
            id='container',
        )
        yield Label(self.text, markup=False, id='text')

        font_input = Input(id='font-input')
        font_input.border_title = 'go to'
        yield font_input

        help_menu = HelpMenu(id='help-menu')
        help_menu.border_title = 'Help Menu'
        yield help_menu

    def on_mount(self) -> None:
    
        my_theme = Theme(
            name='my_theme',
            primary='#31FFFF',
        )

        self.register_theme(my_theme)
        self.theme = 'my_theme'

        self.query_one('#left-text').update(f'Font: {self.fonts[self.index]}')
        self.query_one('#center-text').update(f'{self.index + 1:>3}/{len(self.fonts)}')
        self.query_one('#text').update(self.figlet_render())

        self.query_one('#font-input').visible = self.font_input_visible
        self.query_one('#help-menu').visible = self.help_visible

    def figlet_render(self):
        result = pyfiglet.figlet_format(self.text, font=self.fonts[self.index])
        return result

    def action_next(self):
        if self.index + 1 < len(self.fonts):
            self.index += 1
        self.query_one('#left-text').update(f'Font: {self.fonts[self.index]}')
        self.query_one('#center-text').update(f'{self.index + 1:>3}/{len(self.fonts)}')
        self.query_one('#text').update(self.figlet_render())

    def action_prev(self):
        if self.index -1 >= 0:
            self.index -= 1
        self.query_one('#left-text').update(f'Font: {self.fonts[self.index]}')
        self.query_one('#center-text').update(f'{self.index + 1:>3}/{len(self.fonts)}')
        self.query_one('#text').update(self.figlet_render())

    def action_random_font(self):
        font = random.randint(0, len(self.fonts) - 1)
        self.index = font
        self.query_one('#left-text').update(f'Font: {self.fonts[self.index]}')
        self.query_one('#center-text').update(f'{self.index + 1:>3}/{len(self.fonts)}')
        self.query_one('#text').update(self.figlet_render())

    def action_show_help(self):
        if self.font_input_visible:
            self.font_input_visible= not self.font_input_visible
            self.query_one('#font-input').visible = self.font_input_visible
        else:
            self.help_visible = not self.help_visible
            self.query_one('#help-menu').visible = self.help_visible

    def action_show_font_input(self):
        if self.help_visible:
            self.help_visible = not self.help_visible
            self.query_one('#help-menu').visible = self.help_visible

        self.font_input_visible= not self.font_input_visible
        self.query_one('#font-input').visible = self.font_input_visible
        self.query_one('#font-input').focus()

    def action_quit(self):
        sys.exit()

    @on(Input.Submitted)
    def goto(self, event: Input.Submitted) -> None:
        self.font_input_visible= not self.font_input_visible
        self.query_one('#font-input').visible = self.font_input_visible

        font_num = event.input.value

        if font_num:
            try:
                font_num = int(font_num)

                if font_num < 1:
                    pass
                elif font_num > len(self.fonts):
                    pass
                else:
                    self.index = font_num - 1
                    self.query_one('#left-text').update(f'Font: {self.fonts[self.index]}')
                    self.query_one('#center-text').update(f'{self.index + 1:>3}/{len(self.fonts)}')
                    self.query_one('#text').update(self.figlet_render())
            except ValueError:
                pass


def main():
    parser = argparse.ArgumentParser(description='pyfiglet fonts reader')

    parser.add_argument(
        '-t', '--text',
        type=str, default='text',
        help='Text to render'
    )

    args = parser.parse_args()

    app = FigletView(args.text)
    app.run()


if __name__ == '__main__':
    main()
