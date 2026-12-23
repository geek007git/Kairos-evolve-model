"""Classic desktop styling: compact controls, square borders and system colors."""

STYLE = """
* { font-family: 'Tahoma', 'Segoe UI'; font-size: 12px; }
QMainWindow, QDialog { background: #d4d0c8; color: #161616; }
QWidget { color: #161616; }
QLabel { background: transparent; }
QLabel#eyebrow { color: #4d4d4d; font-size: 11px; font-weight: 600; }
QLabel#title { font-size: 22px; font-weight: 700; color: #111; }
QLabel#subtitle { color: #505050; font-size: 12px; }
QLabel#sectionTitle { font-size: 14px; font-weight: 700; }
QLabel#metric { font-size: 21px; font-weight: 700; color: #0a246a; }
QLabel#badge { color: #1c1c1c; background: #e4e1d9; border: 1px solid #a6a399; padding: 4px 8px; font-size: 11px; }
QFrame#sidebar { background: #d4d0c8; border-right: 1px solid #808080; }
QFrame#sidebar QLabel { color: #333; }
QFrame#sidebar QLabel#brand { color: #0a246a; font-family: 'Georgia'; font-size: 24px; font-weight: 700; }
QFrame#sidebar QLabel#eyebrow { color: #505050; }
QFrame#sidebar QPushButton { text-align: left; padding: 7px 10px; }
QFrame#sidebar QListWidget { background: #fff; border: 1px solid #808080; border-top-color: #666; border-left-color: #666; outline: 0; }
QFrame#sidebar QListWidget::item { padding: 10px 7px; margin: 0; }
QFrame#sidebar QListWidget::item:selected { background: #0a246a; color: white; }
QFrame#hero { background: #ece9e0; border: 1px solid #96938b; border-top-color: #fff; border-left-color: #fff; }
QFrame#card { background: #ece9e0; border: 1px solid #a6a399; border-top-color: #fff; border-left-color: #fff; }
QFrame#rule { background: #808080; max-height: 1px; }
QPushButton { background: #dfdcd4; border: 1px solid #777; border-top-color: #fff; border-left-color: #fff; padding: 6px 11px; min-height: 18px; }
QPushButton:hover { background: #ebe8df; }
QPushButton:pressed { background: #c5c1b8; border-color: #777; border-bottom-color: #fff; border-right-color: #fff; }
QPushButton:disabled { color: #888; background: #d4d0c8; }
QPushButton#primary { font-weight: 700; color: #0a246a; }
QPushButton#primary:disabled { color: #888; }
QLineEdit, QTextEdit, QPlainTextEdit, QSpinBox, QDoubleSpinBox, QComboBox { background: #fff; border: 1px solid #888; border-top-color: #666; border-left-color: #666; padding: 5px; selection-background-color: #0a246a; selection-color: #fff; }
QLineEdit:focus, QTextEdit:focus, QPlainTextEdit:focus { border-color: #0a246a; }
QComboBox { padding-right: 22px; }
QComboBox::drop-down { width: 20px; background: #d4d0c8; border-left: 1px solid #888; }
QComboBox QAbstractItemView { background: #fff; selection-background-color: #0a246a; selection-color: #fff; }
QTabWidget::pane { background: #d4d0c8; border: 1px solid #888; border-top-color: #fff; border-left-color: #fff; }
QTabBar::tab { background: #d4d0c8; color: #333; padding: 8px 14px; border: 1px solid #96938b; border-top-color: #fff; border-left-color: #fff; }
QTabBar::tab:selected { background: #ece9e0; color: #0a246a; font-weight: 700; border-bottom-color: #ece9e0; }
QHeaderView::section { background: #d4d0c8; color: #222; border: 1px solid #aaa; border-top-color: #fff; border-left-color: #fff; padding: 7px; font-size: 11px; font-weight: 600; }
QTreeWidget, QTableWidget, QListWidget { background: #fff; border: 1px solid #888; alternate-background-color: #f3f3ef; selection-background-color: #0a246a; selection-color: #fff; outline: 0; }
QTreeWidget::item, QTableWidget::item { padding: 6px; border-bottom: 1px solid #e8e8e8; }
QTextBrowser { border: 1px solid #999; background: #fff; padding: 10px; }
QScrollArea { background: transparent; border: none; }
QScrollBar:vertical { background: #dfdcd4; width: 14px; border: 1px solid #b5b1a8; }
QScrollBar::handle:vertical { background: #c5c1b8; border: 1px solid #888; border-top-color: #fff; border-left-color: #fff; min-height: 26px; }
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0; }
QSplitter::handle { background: #d4d0c8; width: 4px; height: 4px; }
QProgressBar { background: #eee; border: 1px solid #888; height: 8px; text-align: center; }
QProgressBar::chunk { background: #0a246a; }
QStatusBar { background: #d4d0c8; color: #333; border-top: 1px solid #888; font-size: 11px; }
QMenuBar { background: #d4d0c8; border-bottom: 1px solid #999; padding: 2px; }
QMenuBar::item:selected { background: #0a246a; color: white; }
QMenu { background: #ece9e0; border: 1px solid #888; }
QMenu::item { padding: 5px 26px; }
QMenu::item:selected { background: #0a246a; color: white; }
QGroupBox { border: 1px solid #a6a399; margin-top: 14px; padding: 14px 10px 8px; font-weight: 600; }
QGroupBox::title { subcontrol-origin: margin; left: 8px; padding: 0 4px; }
QToolTip { background: #ffffdc; color: #111; border: 1px solid #777; padding: 5px; }
QCheckBox { padding: 3px; }
"""
