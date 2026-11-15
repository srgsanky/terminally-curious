+++
date = '2026-11-15'
draft = true
title = 'Excel Hints'
description = 'A growing collection of Excel tips: jump to cells from the keyboard and tidy up the unused grid.'
tags = ['excel', 'keyboard', 'shortcuts', 'productivity']
categories = ['tools']
toc = true
+++

## Jump to a cell

Press **Ctrl-G** on Mac or Windows, type a cell address in **Reference**, then press **Return**.

| Reference | Destination |
| --- | --- |
| `B250` | Column B, row 250 |
| `Sheet2!A50` | A50 on another sheet |
| `'Q3 Sales'!D100` | A sheet whose name contains spaces |
| `A1:D500` | Select the entire range |

Alternatively, type the reference into the **Name Box**, left of the formula bar.

## Hide unused rows and columns

Excel’s grid is fixed: deleting trailing rows or columns leaves new blank ones.

For content in `A1:J100`, enter each range in the **Name Box** and press **Return**:

- `101:1048576` → right-click a selected row number → **Hide**.
- `K:XFD` → right-click a selected column letter → **Hide**.

Hiding tidies the view; it does not reduce file size.

## Clear leftover formatting

If file size or scrolling seems excessive, select those unused ranges one at a time and choose **Home → Clear → Clear All**. Save, close, and reopen the workbook to let Excel reset its used area.

**Clear All deletes contents and formatting.** Check for data and formulas you need, and back up first.
