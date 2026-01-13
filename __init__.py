from aqt import gui_hooks
from aqt.browser import Browser
from aqt.qt import Qt, QAction, QApplication, QMenu
import re


_ISOLATE_RE = re.compile(r"[\u200E\u200F\u202A-\u202E\u2066-\u2069]")


def on_ctx_menu_button(browser: Browser) -> None:
    # This guarantees note IDs are in order selected in browser, as oppose to weird order in browser.selected_notes()
    view = browser.form.tableView
    model = browser.table._model
    # Selected rows (preserve visual order)
    rows = sorted(idx.row() for idx in view.selectionModel().selectedRows())

    if not rows:
        return

    # Visible columns only
    visible_columns = [
        col for col in range(model.columnCount()) if not view.isColumnHidden(col)
    ]

    lines: list[str] = []

    # Build header row (visible columns only)
    headers: list[str] = []

    for col in visible_columns:
        header = model.headerData(
            col,
            Qt.Orientation.Horizontal,
            Qt.ItemDataRole.DisplayRole,
        )

        if header is None:
            header = ""

        header = str(header)
        header = _ISOLATE_RE.sub("", header)
        header = header.replace("\t", " ").replace("\n", " ")
        headers.append(header)

    lines.append("\t".join(headers))

    for row in rows:
        values: list[str] = []

        for col in visible_columns:
            index = model.index(row, col)
            value = model.data(index, Qt.ItemDataRole.DisplayRole)

            # Normalize None → empty string
            if value is None:
                value = ""

            # Tabs/newlines break TSV → normalize
            value = str(value)
            value = _ISOLATE_RE.sub("", value)
            value = value.replace("\t", " ").replace("\n", " ")
            values.append(value)

        lines.append("\t".join(values))

    tsv = "\n".join(lines)

    # Copy to system clipboard
    QApplication.clipboard().setText(tsv)


def on_browser_ctx_menu(browser: Browser, menu: QMenu) -> None:
    # Example action (enabled only if notes are selected)
    action = QAction("Copy as TSV", browser)
    action.setEnabled(bool(browser.form.tableView.selectionModel().selectedRows()))
    action.triggered.connect(lambda: on_ctx_menu_button(browser))
    menu.addSeparator()
    menu.addAction(action)


gui_hooks.browser_will_show_context_menu.append(on_browser_ctx_menu)
