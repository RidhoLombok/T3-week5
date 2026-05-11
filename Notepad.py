#Nama: Ahmad Ridho Fakhrezi
#NIM: F1D021025
#Kelas: D

import sys
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QTextEdit, QFileDialog, QMessageBox,
    QToolBar, QStatusBar, QFontDialog, QDialog, QVBoxLayout, QHBoxLayout,
    QLineEdit, QLabel, QDialogButtonBox, QPushButton, QStyle
)
from PySide6.QtGui import QAction, QIcon, QKeySequence, QFont
from PySide6.QtCore import Qt, Slot, QSize


class FindReplaceDialog(QDialog):
    """Custom Find & Replace dialog using QDialogButtonBox."""
    def __init__(self, parent=None, editor: QTextEdit = None):
        super().__init__(parent)
        self.setWindowTitle("Find & Replace")
        self.editor = editor
        self.setMinimumWidth(420)

        # Layouts
        main = QVBoxLayout(self)

        row_find = QHBoxLayout()
        row_find.addWidget(QLabel("Find"))
        self.find_input = QLineEdit()
        row_find.addWidget(self.find_input)
        main.addLayout(row_find)

        row_replace = QHBoxLayout()
        row_replace.addWidget(QLabel("Replace"))
        self.replace_input = QLineEdit()
        row_replace.addWidget(self.replace_input)
        main.addLayout(row_replace)

        # Buttons via QDialogButtonBox + custom buttons
        self.button_box = QDialogButtonBox()
        self.btn_find_next = QPushButton("Find Next")
        self.btn_replace = QPushButton("Replace")
        self.btn_replace_all = QPushButton("Replace All")
        self.btn_close = QPushButton("Close")

        self.button_box.addButton(self.btn_find_next, QDialogButtonBox.ActionRole)
        self.button_box.addButton(self.btn_replace, QDialogButtonBox.ActionRole)
        self.button_box.addButton(self.btn_replace_all, QDialogButtonBox.ActionRole)
        self.button_box.addButton(self.btn_close, QDialogButtonBox.RejectRole)

        main.addWidget(self.button_box)

        # Connections
        self.btn_find_next.clicked.connect(self.find_next)
        self.btn_replace.clicked.connect(self.replace_one)
        self.btn_replace_all.clicked.connect(self.replace_all)
        self.btn_close.clicked.connect(self.reject)

    @Slot()
    def find_next(self):
        needle = self.find_input.text()
        if not needle:
            QMessageBox.information(self, "Find", "Masukkan teks yang ingin dicari.")
            return
        cursor = self.editor.textCursor()
        start = cursor.selectionEnd() if cursor.hasSelection() else cursor.position()
        doc = self.editor.document()
        found = doc.find(needle, start)
        if found.isNull():
            found = doc.find(needle, 0)
            if found.isNull():
                QMessageBox.information(self, "Find", f"'{needle}' tidak ditemukan.")
                return
        self.editor.setTextCursor(found)

    @Slot()
    def replace_one(self):
        cursor = self.editor.textCursor()
        find_text = self.find_input.text()
        replace_text = self.replace_input.text()
        if cursor.hasSelection() and cursor.selectedText() == find_text:
            cursor.insertText(replace_text)
            # after replace, find next
            self.find_next()
        else:
            self.find_next()

    @Slot()
    def replace_all(self):
        find_text = self.find_input.text()
        replace_text = self.replace_input.text()
        if not find_text:
            QMessageBox.information(self, "Replace All", "Masukkan teks yang ingin diganti.")
            return
        # Use document transactions to keep undo stack tidy
        doc = self.editor.document()
        doc.beginTransaction()
        cursor = self.editor.textCursor()
        cursor.beginEditBlock()
        pos = 0
        replaced = 0
        while True:
            found = doc.find(find_text, pos)
            if found.isNull():
                break
            found.insertText(replace_text)
            pos = found.position()
            replaced += 1
        cursor.endEditBlock()
        doc.endTransaction()
        QMessageBox.information(self, "Replace All", f"Diganti: {replaced} kali.")


class Notepad(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Untitled — Notepad")
        self.setMinimumSize(820, 560)

        # Central widget
        self.editor = QTextEdit()
        self.editor.setFont(QFont("Consolas", 12))
        self.editor.setLineWrapMode(QTextEdit.WidgetWidth)
        self.editor.setTabStopDistance(4 * self.editor.fontMetrics().horizontalAdvance(' '))
        self.setCentralWidget(self.editor)

        # State
        self.filename = None
        self.word_wrap = True

        # Build UI
        self._create_actions()
        self._create_menus()
        self._create_toolbar()
        self._create_statusbar()

        # Signals
        self.editor.textChanged.connect(self._on_text_changed)
        self.editor.document().modificationChanged.connect(self._on_modification_changed)

    def _create_actions(self):
        style = QApplication.style()

        # File
        self.new_action = QAction(style.standardIcon(QStyle.SP_FileIcon), "New", self)
        self.new_action.setShortcut(QKeySequence.New)
        self.new_action.triggered.connect(self.new_file)

        self.open_action = QAction(style.standardIcon(QStyle.SP_DialogOpenButton), "Open...", self)
        self.open_action.setShortcut(QKeySequence.Open)
        self.open_action.triggered.connect(self.open_file)

        self.save_action = QAction(style.standardIcon(QStyle.SP_DialogSaveButton), "Save", self)
        self.save_action.setShortcut(QKeySequence.Save)
        self.save_action.triggered.connect(self.save_file)

        self.save_as_action = QAction("Save As...", self)
        self.save_as_action.setShortcut(QKeySequence("Ctrl+Shift+S"))
        self.save_as_action.triggered.connect(self.save_as_file)

        # Edit
        self.undo_action = QAction("Undo", self)
        self.undo_action.setShortcut(QKeySequence.Undo)
        self.undo_action.triggered.connect(self.editor.undo)

        self.redo_action = QAction("Redo", self)
        self.redo_action.setShortcut(QKeySequence.Redo)
        self.redo_action.triggered.connect(self.editor.redo)

        self.cut_action = QAction("Cut", self)
        self.cut_action.setShortcut(QKeySequence.Cut)
        self.cut_action.triggered.connect(self.editor.cut)

        self.copy_action = QAction("Copy", self)
        self.copy_action.setShortcut(QKeySequence.Copy)
        self.copy_action.triggered.connect(self.editor.copy)

        self.paste_action = QAction("Paste", self)
        self.paste_action.setShortcut(QKeySequence.Paste)
        self.paste_action.triggered.connect(self.editor.paste)

        self.select_all_action = QAction("Select All", self)
        self.select_all_action.setShortcut(QKeySequence.SelectAll)
        self.select_all_action.triggered.connect(self.editor.selectAll)

        self.find_action = QAction("Find & Replace...", self)
        self.find_action.setShortcut(QKeySequence.Find)
        self.find_action.triggered.connect(self.open_find_replace)

        # Format
        self.font_action = QAction("Font...", self)
        self.font_action.triggered.connect(self.choose_font)

        self.wrap_action = QAction("Word Wrap", self, checkable=True)
        self.wrap_action.setChecked(True)
        self.wrap_action.triggered.connect(self.toggle_wrap)

        # Help
        self.about_action = QAction("About", self)
        self.about_action.triggered.connect(self.show_about)

    def _create_menus(self):
        menubar = self.menuBar()

        file_menu = menubar.addMenu("File")
        file_menu.addAction(self.new_action)
        file_menu.addAction(self.open_action)
        file_menu.addAction(self.save_action)
        file_menu.addAction(self.save_as_action)

        edit_menu = menubar.addMenu("Edit")
        edit_menu.addAction(self.undo_action)
        edit_menu.addAction(self.redo_action)
        edit_menu.addSeparator()
        edit_menu.addAction(self.cut_action)
        edit_menu.addAction(self.copy_action)
        edit_menu.addAction(self.paste_action)
        edit_menu.addSeparator()
        edit_menu.addAction(self.find_action)
        edit_menu.addSeparator()
        edit_menu.addAction(self.select_all_action)

        format_menu = menubar.addMenu("Format")
        format_menu.addAction(self.font_action)
        format_menu.addAction(self.wrap_action)

        help_menu = menubar.addMenu("Help")
        help_menu.addAction(self.about_action)

    def _create_toolbar(self):
        toolbar = QToolBar("Main Toolbar")
        toolbar.setIconSize(QSize(18, 18))
        style = QApplication.style()
        # Use standard icons where possible
        self.new_action.setIcon(style.standardIcon(QStyle.SP_FileIcon))
        self.open_action.setIcon(style.standardIcon(QStyle.SP_DialogOpenButton))
        self.save_action.setIcon(style.standardIcon(QStyle.SP_DialogSaveButton))
        self.cut_action.setIcon(style.standardIcon(QStyle.SP_TrashIcon))
        self.copy_action.setIcon(style.standardIcon(QStyle.SP_FileDialogDetailedView))
        self.paste_action.setIcon(style.standardIcon(QStyle.SP_FileDialogListView))
        self.find_action.setIcon(style.standardIcon(QStyle.SP_FileDialogContentsView))

        toolbar.addAction(self.new_action)
        toolbar.addAction(self.open_action)
        toolbar.addAction(self.save_action)
        toolbar.addSeparator()
        toolbar.addAction(self.cut_action)
        toolbar.addAction(self.copy_action)
        toolbar.addAction(self.paste_action)
        toolbar.addSeparator()
        toolbar.addAction(self.find_action)
        self.addToolBar(toolbar)

    def _create_statusbar(self):
        self.status = QStatusBar()
        self.setStatusBar(self.status)
        self._update_statusbar()

    @Slot()
    def _on_text_changed(self):
        self._update_statusbar()

    @Slot(bool)
    def _on_modification_changed(self, modified: bool):
        base = self.filename if self.filename else "Untitled"
        title = f"{base} — Notepad"
        if modified:
            title = f"{title} *"
        self.setWindowTitle(title)

    def _update_statusbar(self):
        text = self.editor.toPlainText()
        lines = text.count("\n") + 1 if text else 0
        chars = len(text)
        wrap_status = "ON" if self.word_wrap else "OFF"
        self.status.showMessage(f"Baris: {lines} | Karakter: {chars} | UTF-8 | Word Wrap: {wrap_status}")

    # File operations
    @Slot()
    def new_file(self):
        if not self._maybe_save():
            return
        self.editor.clear()
        self.filename = None
        self.editor.document().setModified(False)
        self._on_modification_changed(False)

    @Slot()
    def open_file(self):
        if not self._maybe_save():
            return
        path, _ = QFileDialog.getOpenFileName(self, "Open File", "", "Text Files (*.txt);;All Files (*)")
        if path:
            try:
                with open(path, "r", encoding="utf-8") as f:
                    self.editor.setPlainText(f.read())
                self.filename = path
                self.editor.document().setModified(False)
                self._on_modification_changed(False)
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Gagal membuka file:\n{e}")

    @Slot()
    def save_file(self):
        if self.filename:
            try:
                with open(self.filename, "w", encoding="utf-8") as f:
                    f.write(self.editor.toPlainText())
                self.editor.document().setModified(False)
                self._on_modification_changed(False)
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Gagal menyimpan file:\n{e}")
        else:
            self.save_as_file()

    @Slot()
    def save_as_file(self):
        path, _ = QFileDialog.getSaveFileName(self, "Save File As", "", "Text Files (*.txt);;All Files (*)")
        if path:
            try:
                with open(path, "w", encoding="utf-8") as f:
                    f.write(self.editor.toPlainText())
                self.filename = path
                self.editor.document().setModified(False)
                self._on_modification_changed(False)
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Gagal menyimpan file:\n{e}")

    def _maybe_save(self) -> bool:
        if self.editor.document().isModified():
            ret = QMessageBox.question(
                self, "Unsaved Changes",
                "Ada perubahan yang belum disimpan. Simpan sekarang?",
                QMessageBox.Yes | QMessageBox.No | QMessageBox.Cancel
            )
            if ret == QMessageBox.Yes:
                self.save_file()
                return not self.editor.document().isModified()
            elif ret == QMessageBox.No:
                return True
            else:
                return False
        return True

    @Slot()
    def choose_font(self):
        font, ok = QFontDialog.getFont(self.editor.font(), self, "Choose Font")
        if ok:
            self.editor.setFont(font)
            self.editor.setTabStopDistance(4 * self.editor.fontMetrics().horizontalAdvance(' '))

    @Slot(bool)
    def toggle_wrap(self, checked: bool):
        self.word_wrap = checked
        if checked:
            self.editor.setLineWrapMode(QTextEdit.WidgetWidth)
        else:
            self.editor.setLineWrapMode(QTextEdit.NoWrap)
        self._update_statusbar()

    @Slot()
    def open_find_replace(self):
        dlg = FindReplaceDialog(self, editor=self.editor)
        dlg.exec()

    @Slot()
    def show_about(self):
        QMessageBox.about(self, "About Notepad Clone",
                          "Notepad Clone\nNama: Budi Santoso\nNIM: 12345678\nDibuat dengan PySide6")

    def closeEvent(self, event):
        if self._maybe_save():
            event.accept()
        else:
            event.ignore()


def main():
    app = QApplication(sys.argv)

    # QSS Styling: readable, neat, selection contrast
    qss = """
    QMainWindow { background: #f6f7f9; }
    QMenuBar { background: #2b2f33; color: #ffffff; font-weight: 600; padding: 4px; }
    QMenuBar::item { padding: 6px 12px; }
    QMenuBar::item:selected { background: #3a3f43; }
    QMenu { background: #ffffff; color: #222222; }
    QToolBar { background: #eef2f5; spacing: 6px; padding: 4px; }
    QStatusBar { background: #2b2f33; color: #ffd54f; padding: 4px; }
    QTextEdit {
        background: #ffffff;
        color: #111111;
        border: 1px solid #d0d7de;
        selection-background-color: #ffd54f;
        selection-color: #000000;
        padding: 8px;
    }
    QPushButton { background: #2b2f33; color: #ffffff; border-radius: 4px; padding: 6px 10px; }
    QPushButton:hover { background: #3a3f43; }
    QLabel { color: #222222; }
    """
    app.setStyleSheet(qss)

    win = Notepad()
    win.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
