from PyQt5.QtCore import (
    Qt,
    QSortFilterProxyModel
)


class DatabaseFilterProxyModel(
        QSortFilterProxyModel
):

    def __init__(self, parent=None):

        super().__init__(parent)

        self.column_filters = {}

        self.setDynamicSortFilter(True)

    def set_column_filter(
            self,
            column,
            allowed_values
    ):

        values = {
            str(value)
            for value in allowed_values
        }

        if values:
            self.column_filters[column] = values
        else:
            self.column_filters.pop(
                column,
                None
            )

        self.invalidateFilter()

    def clear_column_filter(
            self,
            column
    ):

        self.column_filters.pop(
            column,
            None
        )

        self.invalidateFilter()

    def clear_all_filters(self):

        self.column_filters.clear()

        self.invalidateFilter()

    def filterAcceptsRow(
            self,
            source_row,
            source_parent
    ):

        source_model = self.sourceModel()

        if source_model is None:
            return True

        for column, allowed_values in (
                self.column_filters.items()
        ):

            source_index = source_model.index(
                source_row,
                column,
                source_parent
            )

            value = source_model.data(
                source_index,
                Qt.DisplayRole
            )

            if value is None:
                value = ""

            if str(value) not in allowed_values:
                return False

        return True