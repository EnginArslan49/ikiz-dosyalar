import os
import subprocess
from pathlib import Path

from PySide6.QtCore import QAbstractTableModel, QSortFilterProxyModel, Qt, QUrl
from PySide6.QtGui import QColor, QDesktopServices
from PySide6.QtWidgets import (
    QAbstractItemView,
    QComboBox,
    QHBoxLayout,
    QHeaderView,
    QLineEdit,
    QTableView,
    QVBoxLayout,
    QWidget,
)

from models.comparison_result import Status
from ui.components.widgets import makeButton, makeLabel

COLORS = {
    Status.SAME: "#16a34a", Status.DIFFERENT: "#d97706", Status.ONLY_SOURCE: "#6366f1",
    Status.ONLY_TARGET: "#0d9488", Status.ERROR: "#dc2626", Status.SKIPPED: "#64748b",
}
COLUMNS = ("status", "fileName", "relativePath", "sourceSize", "targetSize", "description")


def formatSize(size):
    for unit in ("B", "KB", "MB", "GB"):
        if size < 1024:
            return f"{size:.0f} {unit}" if unit == "B" else f"{size:.1f} {unit}"
        size /= 1024
    return f"{size:.1f} TB"


class ResultModel(QAbstractTableModel):
    def __init__(self, items, translate):
        super().__init__()
        self.items = items
        self.translate = translate

    def rowCount(self, parent=None):
        return len(self.items)

    def columnCount(self, parent=None):
        return len(COLUMNS)

    def headerData(self, section, orientation, role=Qt.DisplayRole):
        if role == Qt.DisplayRole and orientation == Qt.Horizontal:
            return self.translate(COLUMNS[section])
        return None

    def data(self, index, role=Qt.DisplayRole):
        item = self.items[index.row()]
        column = index.column()
        warning = item.hasSizeWarning
        if role == Qt.ForegroundRole and column == 0:
            return QColor("#dc2626" if warning else COLORS[item.status])
        if role == Qt.BackgroundRole and warning:
            return QColor(245, 158, 11, 60)  # Her iki temada okunabilen uyarı zemini.
        if role == Qt.UserRole:  # Boyutlar metne göre değil, sayıya göre sıralanır.
            if column in (3, 4):
                entry = item.source if column == 3 else item.target
                return entry.size if entry else -1
            return self.data(index)
        if role not in (Qt.DisplayRole, Qt.ToolTipRole):
            return None
        if column == 0:
            if warning:
                return "⚠ " + self.translate("sizeWarning")
            return "● " + self.translate(item.status.value)
        if column == 1:
            return item.relativePath.rsplit("/", 1)[-1]
        if column == 2:
            return item.relativePath
        if column in (3, 4):
            entry = item.source if column == 3 else item.target
            return formatSize(entry.size) if entry else "—"
        text = self.translate(item.reason) if item.reason else ""
        if warning:
            difference = abs(item.source.size - item.target.size)
            text += f" ({self.translate('difference')}: {formatSize(difference)})"
        return text


class ResultFilter(QSortFilterProxyModel):
    status = None
    text = ""

    def setCriteria(self, status, text):
        self.status, self.text = status, text.casefold()
        self.invalidate()

    def filterAcceptsRow(self, row, parent):
        item = self.sourceModel().items[row]
        if self.status == "differences":
            matches = item.status != Status.SAME
        elif self.status == "sizeWarning":
            matches = item.hasSizeWarning
        else:
            matches = self.status is None or item.status.value == self.status
        return matches and self.text in item.relativePath.casefold()


class ResultPage(QWidget):
    def __init__(self, translate, items, roots, elapsed, onExport, onBack):
        super().__init__()
        self.roots = roots
        layout = QVBoxLayout(self)
        counts = {status: sum(i.status == status for i in items) for status in Status}
        size = sum(e.size for i in items for e in (i.source, i.target) if e)
        summary = [
            (translate("scanned"), len(items)),
            (translate("same"), counts[Status.SAME]),
            (translate("different"), counts[Status.DIFFERENT]),
            (translate("missing"), counts[Status.ONLY_SOURCE] + counts[Status.ONLY_TARGET]),
            (translate("error"), counts[Status.ERROR]),
            (translate("skipped"), counts[Status.SKIPPED]),
            (translate("totalSize"), formatSize(size)),
            (translate("elapsed"), f"{elapsed:.1f} s"),
        ]
        layout.addWidget(makeLabel("   |   ".join(f"{k}: {v}" for k, v in summary), "heading"))
        warnings = sum(item.hasSizeWarning for item in items)
        self.warningButton = None
        if warnings:
            self.warningButton = makeButton(
                "⚠ " + translate("warningBanner").format(count=warnings), self.showWarnings)
            self.warningButton.setObjectName("warning")
            layout.addWidget(self.warningButton)
        filters = QHBoxLayout()
        self.search = QLineEdit()
        self.search.setPlaceholderText(translate("search"))
        self.statusBox = QComboBox()
        self.statusBox.addItem(translate("all"), None)
        self.statusBox.addItem(translate("differencesOnly"), "differences")
        self.statusBox.addItem(translate("sizeWarning"), "sizeWarning")
        for status in Status:
            self.statusBox.addItem(translate(status.value), status.value)
        filters.addWidget(self.search, 1)
        filters.addWidget(self.statusBox)
        layout.addLayout(filters)
        self.model = ResultModel(items, translate)
        self.proxy = ResultFilter()
        self.proxy.setSourceModel(self.model)
        self.proxy.setSortRole(Qt.UserRole)
        self.table = QTableView()
        self.table.setModel(self.proxy)
        self.table.setSortingEnabled(True)
        self.table.sortByColumn(2, Qt.AscendingOrder)
        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.table.setAlternatingRowColors(True)
        self.table.verticalHeader().hide()
        header = self.table.horizontalHeader()
        header.setStretchLastSection(True)
        header.setSectionResizeMode(QHeaderView.Interactive)
        for column, width in enumerate((170, 160, 220, 110, 110)):
            self.table.setColumnWidth(column, width)
        self.table.doubleClicked.connect(self.openLocation)
        layout.addWidget(self.table)
        layout.addWidget(makeLabel(translate("tableHint"), "muted"))
        buttons = QHBoxLayout()
        buttons.addWidget(makeButton(translate("back"), onBack))
        buttons.addStretch()
        buttons.addWidget(makeButton(translate("export"), onExport, primary=True))
        layout.addLayout(buttons)
        self.search.textChanged.connect(self.applyFilter)
        self.statusBox.currentIndexChanged.connect(self.applyFilter)

    def showWarnings(self):
        self.search.clear()
        self.statusBox.setCurrentIndex(self.statusBox.findData("sizeWarning"))

    def applyFilter(self):
        self.proxy.setCriteria(self.statusBox.currentData(), self.search.text())

    def openLocation(self, index):
        item = self.model.items[self.proxy.mapToSource(index).row()]
        entry = item.source or item.target
        path = entry.fullPath if entry else Path(self.roots[0])
        # Dosya çalıştırılmaz; yalnızca bulunduğu konum gösterilir.
        if os.name == "nt" and path.exists():
            subprocess.Popen(["explorer", "/select,", str(path)])
        else:
            QDesktopServices.openUrl(QUrl.fromLocalFile(str(path.parent)))
