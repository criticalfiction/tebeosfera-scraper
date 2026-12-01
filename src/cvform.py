''' ===========================================================================

This module defines CVForm, the base class for all Tebeosfera Scraper
forms. It extends PersistentForm with common defaults and the context-
manager protocol used by the scrape engine.

License: Apache 2.0

=========================================================================== '''
import clr
import log

from persistentform import PersistentForm

clr.AddReference('System.Windows.Forms')
from System.Windows.Forms import Form, FormBorderStyle, AutoScaleMode, \
    Keys, MessageBox, MessageBoxButtons, MessageBoxIcon, Button, \
    FlowLayoutPanel, FlowDirection, AutoSizeMode, Padding, Label, CheckBox, \
    TextRenderer, TextFormatFlags

clr.AddReference('System.Drawing')
from System.Drawing import SizeF, Size, Point, ContentAlignment


# ===========================================================================
# Text that fits at 96 DPI can need more room on other displays: if the font
# is scaled for the display but the layout isn't (or less), a fixed-size
# label hides its last line, a checkbox cuts off the end of its text and a
# button shows only its first word. Everything that shows text in a form
# must be sized from its text, not in pixels: see CVForm.add_column,
# CVForm.wrap_text and CVForm.add_button_row, and test_ui.py, which checks
# it all with a font 1.5 times bigger.
def text_height(control, width):
    '''The height control needs to show all its text, wrapped at width.'''
    if isinstance(control, Label):
        return control.GetPreferredSize(Size(width, 0)).Height
    if isinstance(control, CheckBox):
        one_line = control.GetPreferredSize(Size.Empty)
        text = TextRenderer.MeasureText(control.Text, control.Font)
        box = one_line.Width - text.Width        # the tick box and spacing
        wrapped = TextRenderer.MeasureText(control.Text, control.Font,
                                           Size(width - box, 0),
                                           TextFormatFlags.WordBreak)
        # at least a normal checkbox row (23 px at 96 DPI for an 8pt font)
        return max(control.Font.Height + 10,
                   wrapped.Height + one_line.Height - text.Height)
    return control.Height




# ===========================================================================
class CVForm(PersistentForm):
    '''
    The base class for all scraper forms. Provides common window settings,
    a context-manager protocol (used as `with FormClass(...) as f:`), and
    global keyboard shortcuts.
    '''

    def __init__(self, parent=None, persist_loc_key_s=None,
                 persist_size_key_s=None):
        # All CVForms are fixed-size, so only the location is persisted;
        # persist_size_key_s is accepted for compatibility but ignored.
        del persist_size_key_s
        super(CVForm, self).__init__(persist_loc_key_s, None, parent)

        # Layouts are written in pixels at 96 DPI. ComicRack runs DPI-aware,
        # so tell WinForms to scale everything (positions, sizes and
        # ClientSize) to the current display, as the Bedetheque plugin does.
        self.AutoScaleDimensions = SizeF(96.0, 96.0)
        self.AutoScaleMode = AutoScaleMode.Dpi

        # Common defaults for all scraper forms
        self.FormBorderStyle = FormBorderStyle.FixedSingle
        self.MaximizeBox = False
        self.MinimizeBox = False
        self.ShowInTaskbar = False
        self.KeyPreview = True

    # =========================================================================
    def add_column(self, left, top, width):
        '''
        Adds a panel at (left, top) (96 DPI units) that stacks what is added
        to it one under another, as tall as its contents need, and returns
        it. Use it for labels, check boxes and the button row of a form
        whose height isn't fixed (see wrap_text and add_button_row), and set
        AutoSizeMode to GrowAndShrink on the form so it fits the column.
        '''
        column = FlowLayoutPanel()
        column.FlowDirection = FlowDirection.TopDown
        column.WrapContents = False
        column.AutoSize = True
        column.AutoSizeMode = AutoSizeMode.GrowAndShrink
        column.Margin = Padding(0)
        column.Padding = Padding(0)
        column.MinimumSize = Size(width, 0)
        column.Location = Point(left, top)
        self.Controls.Add(column)
        return column

    # =========================================================================
    @staticmethod
    def wrap_text(control, width, space_below=0):
        '''
        Makes a Label or CheckBox as tall as its text needs, wrapping it at
        width (96 DPI units), instead of the fixed height that cuts the end
        of the text off when the font is bigger than the layout assumed.
        Meant for controls inside an add_column panel.
        '''
        control.Margin = Padding(0, 0, 0, space_below)
        if isinstance(control, CheckBox):
            # A CheckBox doesn't wrap its text when it sizes itself (it
            # shows one line, cut off), so give it the height its wrapped
            # text needs, again whenever its width or font changes.
            control.AutoSize = False
            control.Size = Size(width, 23)

            def refit(sender, event):
                height = text_height(control, control.Width)
                wraps = height > control.Font.Height + 10
                control.CheckAlign = ContentAlignment.TopLeft if wraps \
                    else ContentAlignment.MiddleLeft
                control.TextAlign = control.CheckAlign
                if control.Height != height:
                    control.Height = height
            control.HandleCreated += refit
            control.FontChanged += refit
            control.SizeChanged += refit
        else:
            control.AutoSize = True
            control.MaximumSize = Size(width, 0)
        return control

    # =========================================================================
    def add_button_row(self, specs, left, top, min_width=90, parent=None):
        '''
        Adds a row of buttons, one for each (text, click handler) in specs,
        with its top left corner at (left, top) (96 DPI units), and returns
        the buttons. With parent (an add_column panel) the row goes at the
        end of the column instead, and left and top are not used.

        Always use this, never fixed-size buttons: a button sized in pixels
        cuts its text off ("Search Issues" shows as "Search") as soon as the
        font is bigger than the layout assumed, e.g. on a scaled display.
        Here each button is as wide as its text needs (at least min_width),
        and the row and the form grow with them.
        '''
        row = FlowLayoutPanel()
        row.FlowDirection = FlowDirection.LeftToRight
        row.WrapContents = False
        row.AutoSize = True
        row.AutoSizeMode = AutoSizeMode.GrowAndShrink
        row.Margin = Padding(0)
        row.Padding = Padding(0)
        if parent is None:
            row.Location = Point(left, top)
        buttons = []
        for text, handler in specs:
            btn = Button()
            btn.Text = text
            btn.AutoSize = True
            btn.AutoSizeMode = AutoSizeMode.GrowAndShrink
            btn.MinimumSize = Size(min_width, 30)
            btn.Margin = Padding(0, 0, 10, 0)
            btn.Click += handler
            row.Controls.Add(btn)
            buttons.append(btn)
        (parent or self).Controls.Add(row)
        # The form is sized in pixels too; let it grow to fit the row.
        self.AutoSize = True
        self.AutoSizeMode = AutoSizeMode.GrowOnly
        return buttons

    # =========================================================================
    def ShowDialog(self, owner=None):
        '''Overrides ShowDialog to default the owner to our parent.'''
        if owner is None:
            owner = self.Owner
        return super(CVForm, self).ShowDialog(owner)

    # =========================================================================
    def show_form(self):
        '''
        Shows this form as a modal dialog and returns a form-specific result.
        Subclasses must override this.
        '''
        raise NotImplementedError('show_form() must be implemented by subclass')

    # =========================================================================
    def ProcessCmdKey(self, msg, keyData):
        '''Handles global keyboard shortcuts.'''
        # Escape closes the form
        if keyData == Keys.Escape:
            self.Close()
            return True
        # Ctrl+Shift+L saves the log (for debugging)
        if keyData == (Keys.Control | Keys.Shift | Keys.L):
            try:
                cache_dir = getattr(Resources, 'LOCAL_CACHE_DIRECTORY', '')
                MessageBox.Show(self, 'Debug log available in:\n' +
                               str(cache_dir),
                               'Log Location',
                               MessageBoxButtons.OK, MessageBoxIcon.Information)
            except:
                pass
            return True
        return super(CVForm, self).ProcessCmdKey(msg, keyData)

    # =========================================================================
    # Context manager protocol (used as: with SeriesForm(...) as f: result = f.show_form())
    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        try:
            self.Close()
            self.Dispose()
        except:
            pass
        return False  # don't suppress exceptions


# ===========================================================================
# Allow access to Resources in the module scope (used by ProcessCmdKey)
from resources import Resources
