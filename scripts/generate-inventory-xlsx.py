#!/usr/bin/env python3

import csv
import sys
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.table import Table, TableStyleInfo


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_SOURCE = ROOT / "data" / "Home.Network.Inventory.csv"
DEFAULT_OUTPUT = ROOT / "data" / "Home.Network.Inventory.xlsx"

HEADER_FILL = PatternFill("solid", fgColor="1F4E78")
STATUS_FILLS = {
    "Active": PatternFill("solid", fgColor="C6EFCE"),
    "Inactive": PatternFill("solid", fgColor="FCE4D6"),
    "Needs verification": PatternFill("solid", fgColor="FFF2CC"),
    "Needs inventory": PatternFill("solid", fgColor="FFF2CC"),
    "Out of scope": PatternFill("solid", fgColor="D9EAD3"),
    "Planned": PatternFill("solid", fgColor="DDEBF7"),
}


def load_inventory(source: Path) -> tuple[list[str], list[dict[str, str]]]:
    with source.open(newline="", encoding="utf-8") as inventory_file:
        reader = csv.DictReader(inventory_file)
        if not reader.fieldnames:
            raise ValueError("Inventory CSV has no header row.")
        return list(reader.fieldnames), list(reader)


def build_workbook(headers: list[str], rows: list[dict[str, str]]) -> Workbook:
    workbook = Workbook()
    worksheet = workbook.active
    if worksheet is None:
        raise RuntimeError("Workbook did not create an active worksheet.")
    worksheet.title = "Network Inventory"
    worksheet.freeze_panes = "A2"
    worksheet.sheet_view.showGridLines = False

    worksheet.append(headers)
    for row in rows:
        worksheet.append([row.get(header, "") for header in headers])

    for cell in worksheet[1]:
        cell.fill = HEADER_FILL
        cell.font = Font(color="FFFFFF", bold=True)
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    worksheet.row_dimensions[1].height = 30

    last_row = worksheet.max_row
    last_column = worksheet.max_column
    table = Table(displayName="NetworkInventory", ref=f"A1:{worksheet.cell(last_row, last_column).coordinate}")
    table.tableStyleInfo = TableStyleInfo(
        name="TableStyleMedium2", showFirstColumn=False, showLastColumn=False, showRowStripes=True
    )
    worksheet.add_table(table)
    worksheet.auto_filter.ref = table.ref

    widths = {
        "Network Name": 24,
        "Network Name Status": 20,
        "Brand/Make": 18,
        "Model": 24,
        "Category": 22,
        "Role": 36,
        "Connection Type": 17,
        "MAC Address": 20,
        "Address Assignment": 20,
        "Current IP": 16,
        "Reserved IP": 16,
        "Phase": 10,
        "Status": 22,
        "Notes": 65,
    }
    column_by_header = {header: index + 1 for index, header in enumerate(headers)}
    for header, width in widths.items():
        if header in column_by_header:
            worksheet.column_dimensions[get_column_letter(column_by_header[header])].width = width

    for row_number in range(2, last_row + 1):
        worksheet.row_dimensions[row_number].height = 30
        for cell in worksheet[row_number]:
            cell.alignment = Alignment(vertical="top", wrap_text=True)
        status_cell = worksheet.cell(row_number, column_by_header["Status"])
        status = status_cell.value
        if isinstance(status, str) and status in STATUS_FILLS:
            status_cell.fill = STATUS_FILLS[status]

    legend = workbook.create_sheet("Legend")
    legend.sheet_view.showGridLines = False
    legend.append(["Field", "Meaning"])
    legend.append(["Network Name", "Current local network device name. Blank means it has not yet been verified."])
    legend.append(["Network Name Status", "Verified = observed on the local network; Planned = intended value; Historical = prior record; Not verified = unknown."])
    legend.append(["Current IP", "Observed live address. Blank means not yet verified."])
    legend.append(["Reserved IP", "Intended CR200A DHCP reservation. It is not assumed to be active."])
    legend.append(["Address Assignment", "Verified = observed; Planned = intended; Historical = previously observed; Not assigned = unknown or not applicable."])
    legend.append(["Phase", "1 = Verizon stabilization; 2 = Spectrum repair; 3 = Omada dual-WAN deployment."])
    legend.append(["Status", "Active, inactive, planning, and verification state for the listed interface."])
    for cell in legend[1]:
        cell.fill = HEADER_FILL
        cell.font = Font(color="FFFFFF", bold=True)
    legend.column_dimensions["A"].width = 24
    legend.column_dimensions["B"].width = 100
    for row in legend.iter_rows(min_row=2):
        for cell in row:
            cell.alignment = Alignment(vertical="top", wrap_text=True)
    legend.freeze_panes = "A2"

    return workbook


def main() -> None:
    source = Path(sys.argv[1]).expanduser() if len(sys.argv) > 1 else DEFAULT_SOURCE
    output = Path(sys.argv[2]).expanduser() if len(sys.argv) > 2 else DEFAULT_OUTPUT
    headers, rows = load_inventory(source)
    output.parent.mkdir(parents=True, exist_ok=True)
    build_workbook(headers, rows).save(output)
    print(f"Created {output} from {source} ({len(rows)} records).")


if __name__ == "__main__":
    main()