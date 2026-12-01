''' ===========================================================================

This module defines StandaloneForm, the dialog shown after the user picks
an issue found by issue search. The collection such an issue belongs to
often has nothing to do with it, so the user chooses what the collection
name, the issue number and the issue's own title are filed under.

License: Apache 2.0

=========================================================================== '''
import clr
import log
from utils import sstr
from cvform import CVForm
from dbmodels import StandaloneOptions

clr.AddReference('System.Windows.Forms')
from System.Windows.Forms import Label, CheckBox, DialogResult, \
    AutoSizeMode, Padding

clr.AddReference('System.Drawing')


# ===========================================================================
class StandaloneFormResult(object):
    '''
    The result of the StandaloneForm dialog.
    id: 'OK'|'BACK'|'CANCEL'. For OK, get_options() is the StandaloneOptions
    the user chose.
    '''

    def __init__(self, dialog_result, options=None):
        self.__options = options
        if dialog_result == DialogResult.OK:
            self.__id = 'OK'
        elif dialog_result == DialogResult.Retry:
            self.__id = 'BACK'
        else:
            self.__id = 'CANCEL'

    def equals(self, id_s):
        return self.__id == id_s

    def get_options(self):
        return self.__options

    def get_debug_string(self):
        if self.__options:
            return '%s: %s' % (self.__id.lower(), sstr(self.__options))
        return self.__id.lower()


# ===========================================================================
class StandaloneForm(CVForm):
    '''
    A dialog with one checkbox for each way of filing a standalone issue,
    each showing the value it will set. The checkboxes start as the
    options passed in (from the configuration; none by default, which
    files the issue as usual).
    '''

    def __init__(self, parent, issue, options):
        super(StandaloneForm, self).__init__(parent, 'standaloneform_loc',
                                             'standaloneform_sz')
        self.Text = 'Issue Search Options'
        self.__issue = issue
        self.__options = options
        self.__result_options = None
        self.__alt_series = None
        self.__alt_number = None
        self.__series_from_title = None

        self.__build_ui()

    # =========================================================================
    def __build_ui(self):
        issue = self.__issue

        # Laid out as a column so each text is as tall as it needs to be
        # (see CVForm.add_column), whatever the font size.
        column = self.add_column(10, 8, 450)

        header = Label()
        header.Text = ('This issue was found by searching for the issue, '
                       'not its collection. Leave all unticked to file it '
                       'as usual (the collection as Series, the issue '
                       'number as Number), or choose:')
        column.Controls.Add(self.wrap_text(header, 450, 8))

        def checkbox(text, checked, enabled):
            cb = CheckBox()
            cb.Text = text
            cb.Checked = checked and enabled
            cb.Enabled = enabled
            column.Controls.Add(self.wrap_text(cb, 445, 10))
            return cb

        collection = issue.series_name_s
        number = issue.issue_num_s
        title = issue.title_s
        self.__alt_series = checkbox(
            'Alternate Series: "%s" (the collection)' % collection,
            self.__options.alt_series, bool(collection))
        self.__alt_number = checkbox(
            'Alternate Number: "%s" (the issue number; the book\'s '
            'Number is left alone)' % number,
            self.__options.alt_number, bool(number))
        self.__series_from_title = checkbox(
            'Series: "%s" (the issue\'s own title; Title is left '
            'alone)' % title,
            self.__options.series_from_title, bool(title))

        buttons = self.add_button_row([
            ('OK', self.__on_ok),
            ('Go Back', self.__on_back),
            ('Cancel', self.__on_cancel)], 0, 0, parent=column)
        self.AcceptButton = buttons[0]

        # The form fits its content.
        self.AutoSizeMode = AutoSizeMode.GrowAndShrink
        self.Padding = Padding(0, 0, 10, 10)

    # =========================================================================
    def __on_ok(self, sender, event):
        self.__result_options = StandaloneOptions(
            self.__alt_series.Checked, self.__alt_number.Checked,
            self.__series_from_title.Checked)
        self.DialogResult = DialogResult.OK
        self.Close()

    # =========================================================================
    def __on_back(self, sender, event):
        self.DialogResult = DialogResult.Retry  # BACK
        self.Close()

    # =========================================================================
    def __on_cancel(self, sender, event):
        self.DialogResult = DialogResult.Cancel
        self.Close()

    # =========================================================================
    def show_form(self):
        '''Shows the form and returns a StandaloneFormResult.'''
        dialog_result = self.ShowDialog()
        return StandaloneFormResult(dialog_result, self.__result_options)
