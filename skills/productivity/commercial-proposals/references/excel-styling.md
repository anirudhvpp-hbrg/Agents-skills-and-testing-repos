# Excel Styling Reference (openpyxl)

Professional formatting for business/client-facing workbooks. Based on the commercial-proposals pattern.

## Standard Imports

```python
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
```

## Style Constants

```python
# Colors
header_fill   = PatternFill(start_color="2F5496", end_color="2F5496", fill_type="solid")  # Dark blue
green_fill    = PatternFill(start_color="E2EFDA", end_color="E2EFDA", fill_type="solid")  # Light green (totals)
subheader_fill = PatternFill(start_color="D6E4F0", end_color="D6E4F0", fill_type="solid") # Light blue (categories)

# Fonts
header_font  = Font(name="Calibri", bold=True, size=11, color="FFFFFF")
bold_font    = Font(name="Calibri", bold=True, size=10)
data_font    = Font(name="Calibri", size=10)
title_font   = Font(name="Calibri", bold=True, size=14, color="2F5496")
note_font    = Font(name="Calibri", italic=True, size=9, color="666666")
red_font     = Font(name="Calibri", size=10, color="C00000")  # Excluded items
green_font   = Font(name="Calibri", size=10, color="548235")  # Included items

# Borders
thin_border = Border(
    left=Side(style='thin'), right=Side(style='thin'),
    top=Side(style='thin'), bottom=Side(style='thin')
)
thick_bottom = Border(
    left=Side(style='thin'), right=Side(style='thin'),
    top=Side(style='thin'), bottom=Side(style='medium')
)

# Alignment
center_wrap = Alignment(horizontal='center', wrap_text=True)
wrap_text   = Alignment(wrap_text=True)
```

## Helper Functions

```python
def write_header(ws, row, headers):
    """Write styled header row with dark blue background."""
    for c, h in enumerate(headers, 1):
        cell = ws.cell(row=row, column=c, value=h)
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = center_wrap
        cell.border = thin_border

def write_row(ws, row, values, bold=False, fill=None):
    """Write a data row with thin borders."""
    for c, v in enumerate(values, 1):
        cell = ws.cell(row=row, column=c, value=v)
        cell.font = Font(name="Calibri", bold=bold, size=10)
        cell.border = thin_border
        cell.alignment = wrap_text
        if fill:
            cell.fill = fill

def auto_width(ws, min_w=12, max_w=40):
    """Auto-size columns with min/max constraints."""
    for col_cells in ws.columns:
        letter = get_column_letter(col_cells[0].column)
        best = min_w
        for cell in col_cells:
            if cell.value:
                best = max(best, min(len(str(cell.value)) + 2, max_w))
        ws.column_dimensions[letter].width = best
```

## Multi-Sheet Workbook Pattern

```python
from openpyxl import Workbook

wb = Workbook()

# Sheet 1: Setup
ws1 = wb.active
ws1.title = "Sheet Name"
ws1.sheet_properties.tabColor = "2F5496"  # Color-code tabs

# Sheet 2+: Create
ws2 = wb.create_sheet("Another Sheet")
ws2.sheet_properties.tabColor = "C55A11"

# Title row (merged)
ws1.merge_cells('A1:E1')
ws1['A1'] = "Document Title"
ws1['A1'].font = Font(name="Calibri", bold=True, size=14, color="2F5496")
ws1.row_dimensions[1].height = 30

# Subtitle row
ws1.merge_cells('A2:E2')
ws1['A2'] = "Subtitle / context"
ws1['A2'].font = Font(name="Calibri", italic=True, size=10, color="666666")
```

## Green Color for Totals

```python
# Write total row with green background and thick bottom border
write_row(ws, r, total_values, bold=True, fill=green_fill)
for c in range(1, len(total_values) + 1):
    ws.cell(row=r, column=c).border = thick_bottom
```

## Included / Excluded Sections

```python
# Included
r += 1
ws.cell(row=r, column=1, value="Included").font = Font(bold=True, size=10, color="548235")
r += 1
for item in included_list:
    ws.cell(row=r, column=1, value=f"✓  {item}").font = green_font
    r += 1

# Excluded
r += 1
ws.cell(row=r, column=1, value="Excluded (unless separately scoped)").font = Font(bold=True, size=10, color="C00000")
r += 1
for item in excluded_list:
    ws.cell(row=r, column=1, value=f"✗  {item}").font = red_font
    r += 1
```

## Tips

- Always set `column_dimensions` for the first column wider (40-45) for component names
- Use `ws.row_dimensions[r].height = 40` for rows that wrap long text
- Title row height: 30. Subtitle: standard with italic formatting
- Tab colors make workbooks much more navigable — use them
- For financial figures, use strings like "INR XX-XX lakh" rather than raw numbers to avoid Excel floating-point issues with large ranges